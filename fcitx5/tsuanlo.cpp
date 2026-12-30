// SPDX-License-Identifier: GPL-3.0-only
#include "decoder.h"
#include <fcitx-utils/fs.h>
#include <fcitx-utils/log.h>
#include <fcitx/addonfactory.h>
#include <fcitx/addonmanager.h>
#include <fcitx/candidatelist.h>
#include <fcitx/inputcontext.h>
#include <fcitx/inputcontextmanager.h>
#include <fcitx/inputcontextproperty.h>
#include <fcitx/inputmethodengine.h>
#include <fcitx/inputpanel.h>
#include <fcitx/instance.h>
#if __has_include(<fcitx-utils/standardpaths.h>)
#include <fcitx-utils/standardpaths.h>
#define TSUANLO_NEW_PATHS
#endif
#ifndef TSUANLO_NEW_PATHS
#include <fcitx-utils/standardpath.h>
#endif
#include <fcntl.h>
#include <unistd.h>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <string>

namespace {
using namespace fcitx;
using namespace std;

#ifdef TSUANLO_NEW_PATHS
using Paths = StandardPaths;
constexpr auto PkgData = StandardPathsType::PkgData;
#else
using Paths = StandardPath;
constexpr auto PkgData = StandardPath::Type::PkgData;
#endif
constexpr char History[] = "tsuanlo/user.history.tsv";

tsuanlo::Decoder loadDecoder() {
    auto &paths = Paths::global();
    ifstream sounds(paths.locate(PkgData, "tsuanlo/syllables.tsv"));
    ifstream words(paths.locate(PkgData, "tsuanlo/words.tsv"));
    ifstream priority(paths.locate(PkgData, "tsuanlo/priority.tsv"));
    filesystem::path dir = paths.userDirectory(PkgData);
    ifstream personal, history;
    if (!dir.empty()) {
        personal.open(dir / "tsuanlo/personal.tsv");
        history.open(dir / History);
    }
    return {sounds, words, priority, personal, history};
}

// StandardPaths::safeSave applies the process umask to the final file.
// Keep the temporary file's owner-only mode when replacing personal data.
bool saveHistory(string_view data) {
    filesystem::path dir = Paths::global().userDirectory(PkgData);
    if (dir.empty()) return false;
    auto path = dir / History;
    error_code error;
    filesystem::create_directories(path.parent_path(), error);
    if (error) return false;
    string tmp = path.string() + ".XXXXXX";
    int fd = mkostemp(tmp.data(), O_CLOEXEC);
    if (fd < 0) return false;
    while (!data.empty()) {
        auto n = fs::safeWrite(fd, data.data(), data.size());
        if (n <= 0) break;
        data.remove_prefix(n);
    }
    if (close(fd) == 0 && data.empty() && rename(tmp.c_str(), path.c_str()) == 0)
        return true;
    unlink(tmp.c_str());
    return false;
}

bool personalized(InputContext *ic) {
    return !ic->capabilityFlags().testAny(CapabilityFlag::PasswordOrSensitive);
}

struct State : InputContextProperty {
    string keys;
    string roman;
    bool complete = false;
};

class Engine;
class Choice final : public CandidateWord {
public:
    Choice(Engine *engine, tsuanlo::Candidate item)
        : CandidateWord(Text(item.text)), engine_(engine), item_(std::move(item)) {}
    void select(InputContext *ic) const override;

private:
    Engine *engine_;
    tsuanlo::Candidate item_;
};

class Engine final : public InputMethodEngine {
    FactoryFor<State> state_{[](InputContext &) { return new State; }};
    tsuanlo::Decoder decoder_ = loadDecoder();
    bool dirty_ = false;

    void refresh(InputContext *ic) {
        auto &panel = ic->inputPanel();
        panel.reset();
        auto &s = *ic->propertyFor(&state_);
        auto result = decoder_.convert(s.keys, personalized(ic));
        s.roman = std::move(result.roman);
        s.complete = result.complete;
        if (!s.keys.empty()) {
            Text preedit(s.roman, TextFormatFlag::Underline);
            preedit.setCursor(s.roman.size());
            if (ic->capabilityFlags().test(CapabilityFlag::Preedit))
                panel.setClientPreedit(preedit);
            else
                panel.setPreedit(preedit);
        }
        if (!result.candidates.empty()) {
            auto list = make_unique<CommonCandidateList>();
            list->setPageSize(5);
            list->setSelectionKey(Key::keyListFromString("1 2 3 4 5"));
            list->setCursorPositionAfterPaging(CursorPositionAfterPaging::ResetToFirst);
            for (auto &item : result.candidates)
                list->append<Choice>(this, std::move(item));
            list->setGlobalCursorIndex(0);
            panel.setCandidateList(move(list));
        }
        ic->updatePreedit();
        ic->updateUserInterface(UserInterfaceComponent::InputPanel);
    }

public:
    explicit Engine(Instance *instance) {
        instance->inputContextManager().registerProperty("tsuanlo", &state_);
    }

    void save() override {
        if (!dirty_) return;
        if (saveHistory(decoder_.history())) dirty_ = false;
        else FCITX_WARN() << "Minnan Typing E3: cannot save word counts";
    }

    void select(InputContext *ic, const tsuanlo::Candidate &item) {
        if (personalized(ic)) {
            decoder_.learn(item);
            dirty_ = true;
        }
        commit(ic, item.consumed, item.text);
    }

    void commit(InputContext *ic, size_t length, string text) {
        ic->propertyFor(&state_)->keys.erase(0, length);
        ic->commitString(text);
        refresh(ic);
    }

    void reset(const InputMethodEntry &, InputContextEvent &event) override {
        auto *ic = event.inputContext();
        ic->propertyFor(&state_)->keys.clear();
        refresh(ic);
    }

    void keyEvent(const InputMethodEntry &, KeyEvent &event) override {
        if (event.isRelease()) return;
        auto key = event.key();
        auto *ic = event.inputContext();
        auto &s = *ic->propertyFor(&state_);
        auto list = ic->inputPanel().candidateList();
        if (!key.states() && key.isLAZ()) {
            s.keys += static_cast<char>(key.sym());
        } else if (s.keys.empty()) {
            return;
        } else if (key.check(FcitxKey_BackSpace)) {
            s.keys.pop_back();
        } else if (key.check(FcitxKey_Escape)) {
            s.keys.clear();
        } else if (key.check(FcitxKey_Return) || key.check(FcitxKey_KP_Enter)) {
            event.filterAndAccept();
            if (s.complete) commit(ic, s.keys.size(), s.roman);
            return;
        } else if (key.check(FcitxKey_space) || key.digitSelection() >= 0) {
            event.filterAndAccept();
            int index = key.check(FcitxKey_space) ? 0 : key.digitSelection();
            if (list && index < list->size()) list->candidate(index).select(ic);
            return;
        } else if (list && (key.check(FcitxKey_Page_Up) || key.check(FcitxKey_minus) ||
                            key.check(FcitxKey_Page_Down) || key.check(FcitxKey_equal))) {
            auto *pages = list->toPageable();
            bool next = key.check(FcitxKey_Page_Down) || key.check(FcitxKey_equal);
            if (next && pages->hasNext()) pages->next();
            if (!next && pages->hasPrev()) pages->prev();
            event.filterAndAccept();
            ic->updateUserInterface(UserInterfaceComponent::InputPanel);
            return;
        } else {
            return;
        }
        event.filterAndAccept();
        refresh(ic);
    }
};

void Choice::select(InputContext *ic) const {
    engine_->select(ic, item_);
}

class Factory final : public AddonFactory {
public:
    AddonInstance *create(AddonManager *manager) override {
        return new Engine(manager->instance());
    }
};
} // namespace

FCITX_ADDON_FACTORY(Factory)
