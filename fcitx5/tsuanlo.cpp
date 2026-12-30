// SPDX-License-Identifier: GPL-3.0-only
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
#include <fstream>
#include <string>
#include <unordered_map>
#include <vector>

namespace {
using namespace fcitx;
using namespace std;

struct State : InputContextProperty {
    string keys;
    string roman;
    bool complete = false;
};

class Engine;
class Choice final : public CandidateWord {
public:
    Choice(Engine *engine, size_t length, const string &word)
        : CandidateWord(Text(word)), engine_(engine), length_(length) {}
    void select(InputContext *ic) const override;

private:
    Engine *engine_;
    size_t length_;
};

class Engine final : public InputMethodEngine {
    FactoryFor<State> state_{[](InputContext &) { return new State; }};
    unordered_map<string, string> sounds_;
    unordered_map<string, vector<string>> words_;

    static ifstream openData(const string &name) {
#ifdef TSUANLO_NEW_PATHS
        return ifstream(StandardPaths::global().locate(
            StandardPathsType::PkgData, "tsuanlo/" + name));
#else
        return ifstream(StandardPath::global().locate(
            StandardPath::Type::PkgData, "tsuanlo/" + name));
#endif
    }

    void refresh(InputContext *ic) {
        auto &panel = ic->inputPanel();
        panel.reset();
        auto &s = *ic->propertyFor(&state_);
        s.roman.clear();
        s.complete = !s.keys.empty();
        vector<size_t> ends;
        // A third key belongs to this syllable iff it is a tail or
        // the preceding key is the special nnh/ngh marker.
        for (size_t at = 0; at < s.keys.size();) {
            if (at) s.roman += '-';
            string code = s.keys.substr(at, 2);
            bool special = code.size() == 2 && (code[1] == 'f' || code[1] == 'j');
            if (at + 2 < s.keys.size() &&
                (special || string_view("aeiruvxy").find(s.keys[at+2]) != string_view::npos))
                code += s.keys[at+2];
            at += code.size();
            auto it = sounds_.find(code);
            if (special && code.size() == 2 && sounds_.count(code.substr(0, 1))) {
                s.roman += sounds_.at(code.substr(0, 1)) +
                           (code[1] == 'f' ? "…nnh" : "…ngh");
                s.complete = false;
            } else if (it == sounds_.end()) {
                s.roman += "[" + s.keys.substr(at - code.size()) + "]";
                s.complete = false;
                break;
            } else {
                s.roman += it->second;
                if (code.size() == 1) s.complete = false;
                else if (at <= 15 && words_.count(s.keys.substr(0, at))) ends.push_back(at);
            }
        }
        if (!s.keys.empty()) {
            Text preedit(s.roman, TextFormatFlag::Underline);
            preedit.setCursor(s.roman.size());
            if (ic->capabilityFlags().test(CapabilityFlag::Preedit))
                panel.setClientPreedit(preedit);
            else
                panel.setPreedit(preedit);
        }
        if (!ends.empty()) {
            auto list = make_unique<CommonCandidateList>();
            list->setPageSize(5);
            list->setSelectionKey(Key::keyListFromString("1 2 3 4 5"));
            list->setCursorPositionAfterPaging(CursorPositionAfterPaging::ResetToFirst);
            for (auto i = ends.rbegin(); i != ends.rend(); ++i)
                for (const auto &word : words_.at(s.keys.substr(0, *i)))
                    list->append<Choice>(this, *i, word);
            list->setGlobalCursorIndex(0);
            panel.setCandidateList(move(list));
        }
        ic->updatePreedit();
        ic->updateUserInterface(UserInterfaceComponent::InputPanel);
    }

public:
    explicit Engine(Instance *instance) {
        auto sounds = openData("syllables.tsv"), words = openData("words.tsv");
        string key, value;
        while (sounds >> key >> value) sounds_[key] = value;
        while (words >> key >> value) words_[key].push_back(value);
        if (sounds_.empty() || words_.empty())
            throw runtime_error("Tsuanlo E3: missing dictionary data");
        instance->inputContextManager().registerProperty("tsuanlo", &state_);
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
    engine_->commit(ic, length_, text().toString());
}

class Factory final : public AddonFactory {
public:
    AddonInstance *create(AddonManager *manager) override {
        return new Engine(manager->instance());
    }
};
} // namespace

FCITX_ADDON_FACTORY(Factory)
