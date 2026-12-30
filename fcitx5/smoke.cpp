// SPDX-License-Identifier: GPL-3.0-only
#include <fcitx/action.h>
#include <fcitx/addonmanager.h>
#include <fcitx/candidatelist.h>
#include <fcitx/inputcontext.h>
#include <fcitx/inputmethodengine.h>
#include <fcitx/inputmethodmanager.h>
#include <fcitx/inputpanel.h>
#include <fcitx/instance.h>
#include <fcitx/statusarea.h>
#include <cstdlib>
#include <iostream>
using namespace fcitx;

struct Client : InputContext {
    explicit Client(Instance &instance) : InputContext(instance.inputContextManager()) {
        created();
        focusIn();
    }
    ~Client() override { destroy(); }
    const char *frontend() const override { return "tsuanlo-test"; }
    std::string committed;
    void commitStringImpl(const std::string &s) override { committed += s; }
    void deleteSurroundingTextImpl(int, unsigned int) override {}
    void forwardKeyImpl(const ForwardKeyEvent &) override {}
    void updatePreeditImpl() override {}
};

void check(bool test, const char *label) {
    if (!test) throw std::runtime_error(label);
}

int main(int argc, char **argv) {
    Instance instance(argc, argv);
    instance.addonManager().registerDefaultLoader(nullptr);
    instance.initialize();
    auto *engine = dynamic_cast<InputMethodEngine *>(instance.addonManager().addon("tsuanlo", true));
    check(engine, "load native addon");
    Client client(instance);
    client.setCapabilityFlags(CapabilityFlag::Preedit);
    auto *entry = instance.inputMethodManager().entry("tsuanlo");
    check(entry, "register input method");
    InputMethodActivatedEvent activated("tsuanlo", &client);
    engine->activate(*entry, activated);
    auto actions = client.statusArea().actions(StatusGroup::InputMethod);
    check(actions.size() == 1 && actions.front()->isCheckable(), "script menu");
    auto *script = actions.front();
    auto key = [&](KeySym sym, KeyStates states = KeyStates()) {
        KeyEvent event(&client, Key(sym, states));
        engine->keyEvent(*entry, event);
        check(event.accepted(), "key not accepted");
    };
    auto type = [&](std::string keys) {
        for (char c : keys) key(static_cast<KeySym>(c));
    };
    auto &panel = client.inputPanel();
    auto preedit = [&]() { return panel.clientPreedit().toString(); };
    auto choice = [&](int index = 0) {
        auto list = panel.candidateList();
        return list && index < list->size() ? list->candidate(index).text().toString()
                                            : std::string();
    };
    if (std::getenv("TSUANLO_TEST_RESTART")) {
        check(script->isChecked(&client), "script preference persisted");
        type("zdyplu");
        check(choice() == "食饭", "simplified after restart");
        script->activate(&client);
        check(choice() == "食飯" && !script->isChecked(&client), "menu toggles back");
        key(FcitxKey_Escape);
        type("liho");
        check(choice() == "汝好", "reloaded word preference");
        key(FcitxKey_Escape);
        type("zcxzhlix");
        check(choice() == "泉州人", "personal dictionary");
        key(FcitxKey_Escape);
        client.setCapabilityFlags(CapabilityFlag::Sensitive);
        type("zcxzhlix");
        check(choice() == "泉州恁", "sensitive field ignores personal dictionary");
        key(FcitxKey_Escape);
        std::cout << "Minnan Typing E3 restart test passed\n";
        return 0;
    }
    check(!script->isChecked(&client), "traditional by default");
    type("z");
    check(preedit() == "ts" && !choice().empty(), "leading consonant");
    key(FcitxKey_Return);
    check(client.committed.empty() && preedit() == "ts", "no incomplete romanization");
    type("c");
    check(preedit() == "tsua" && choice() == "蛇", "exact before completion");
    type("xz");
    check(preedit() == "tsuan-ts" && choice() == "泉州", "partial word");
    key(FcitxKey_space);
    check(client.committed == "泉州" && preedit().empty(), "commit completion");
    client.committed.clear();
    type("zcxzh");
    check(preedit() == "tsuan-tsiu", "inline romanization");
    check(choice() == "泉州", "Hanzi only");
    key(FcitxKey_equal);
    check(panel.candidateList()->toPageable()->hasPrev(), "page down");
    key(FcitxKey_minus);
    type("lyqkzdypl");
    check(choice() == "泉州來去食飯", "complete a missing tail in a sentence");
    type("u");
    check(choice() == "泉州來去食飯" && choice(1) == "泉州", "sentence and prefix");
    key(FcitxKey_s, KeyState::Ctrl_Alt);
    check(choice() == "泉州来去食饭" && script->isChecked(&client), "live script toggle");
    key(FcitxKey_2);
    check(client.committed == "泉州" && preedit() == "lai-khir-tsiah-perng", "prefix");
    panel.candidateList()->candidate(0).select(&client);
    check(client.committed == "泉州来去食饭" && preedit().empty(), "choose by mouse");
    script->activate(&client);
    type("kixoalivgclyqkzdyp");
    check(choice() == "今仔日我來去食飯", "long partial sentence");
    type("lu");
    key(FcitxKey_space);
    check(client.committed == "泉州来去食饭今仔日我來去食飯" && preedit().empty(),
          "single space commits more than 15 keys");
    client.committed.clear();
    type("kixoalivlkouoiubo");
    check(choice() == "今仔日汝有閒無", "everyday question");
    key(FcitxKey_Escape);
    type("lkkntdetlucu");
    check(choice() == "汝幾點轉厝", "Quanzhou terng-tshu");
    key(FcitxKey_Escape);
    type("kixoalivoeloyh");
    check(choice() == "今仔日會落雨", "reconsider homophone before completion");
    key(FcitxKey_Escape);
    type("gcblybxzivkixh");
    check(choice() == "我卜買一斤魚", "quantity and partial final word");
    key(FcitxKey_Escape);
    type("lkbeyqkzcxzh");
    check(choice() == "汝欲去泉州", "single reading from a compound");
    key(FcitxKey_Escape);
    type("ouzivkaupaihcukaylivdtsaazia");
    check(choice() == "有一工北風佮日頭相爭", "annotated reading");
    key(FcitxKey_s, KeyState::Ctrl_Alt);
    check(choice() == "有一工北风佮日头相争", "preserve unpaired Hanzi");
    key(FcitxKey_Escape);
    type("zcxzhx");
    check(preedit() == "tsuan-[zhx]" && choice() == "泉", "invalid suffix");
    key(FcitxKey_BackSpace);
    check(choice() == "泉州", "recover after backspace");
    key(FcitxKey_Escape);
    type("sfa");
    key(FcitxKey_BackSpace);
    check(preedit() == "s…nnh" && !choice().empty(), "partial special ending");
    key(FcitxKey_Escape);
    type("zcxzh");
    key(FcitxKey_Return);
    check(client.committed == "tsuan-tsiu", "commit romanization");
    type("liho");
    check(choice() == "你好" && choice(1) == "汝好", "original order");
    key(FcitxKey_2);
    type("liho");
    check(choice() == "汝好", "learn a choice");
    key(FcitxKey_Escape);
    for (auto flag : {CapabilityFlag::Password, CapabilityFlag::Sensitive}) {
        client.setCapabilityFlags(flag);
        type("liho");
        check(choice() == "你好", "private input ignores history");
        key(FcitxKey_1);
    }
    engine->save();
    client.setCapabilityFlags(CapabilityFlags());
    type("pjl");
    check(panel.preedit().toString() == "perngh", "fallback preedit");
    key(FcitxKey_Escape);
    std::cout << "Minnan Typing E3 smoke test passed\n";
}
