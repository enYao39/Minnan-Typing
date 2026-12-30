// SPDX-License-Identifier: GPL-3.0-only
#include <fcitx/addonmanager.h>
#include <fcitx/candidatelist.h>
#include <fcitx/inputcontext.h>
#include <fcitx/inputmethodengine.h>
#include <fcitx/inputmethodmanager.h>
#include <fcitx/inputpanel.h>
#include <fcitx/instance.h>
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
    auto key = [&](KeySym sym) {
        KeyEvent event(&client, Key(sym));
        engine->keyEvent(*entry, event);
        check(event.accepted(), "key not accepted");
    };
    auto type = [&](std::string keys) {
        for (char c : keys) key(static_cast<KeySym>(c));
    };
    auto &panel = client.inputPanel();
    auto preedit = [&]() { return panel.clientPreedit().toString(); };
    type("z");
    check(preedit() == "ts", "leading consonant");
    type("c");
    check(preedit() == "tsua", "vowel");
    type("xzh");
    check(preedit() == "tsuan-tsiu", "inline romanization");
    check(panel.candidateList() && panel.candidateList()->candidate(0).text().toString() == "泉州", "Hanzi only");
    key(FcitxKey_equal);
    check(panel.candidateList()->toPageable()->hasPrev(), "page down");
    key(FcitxKey_minus);
    type("lyqkzdyplu");
    key(FcitxKey_space);
    check(client.committed == "泉州" && preedit() == "lai-khir-tsiah-perng", "prefix");
    key(FcitxKey_1);
    panel.candidateList()->candidate(0).select(&client);
    check(client.committed == "泉州來去食飯" && preedit().empty(), "choose by number and mouse");
    type("sfa");
    key(FcitxKey_BackSpace);
    check(preedit() == "s…nnh", "partial special ending");
    key(FcitxKey_Escape);
    type("zcxzh");
    key(FcitxKey_Return);
    check(client.committed == "泉州來去食飯tsuan-tsiu", "commit romanization");
    client.setCapabilityFlags(CapabilityFlags());
    type("pjl");
    check(panel.preedit().toString() == "perngh", "fallback preedit");
    key(FcitxKey_Escape);
    std::cout << "Tsuanlo E3 smoke test passed\n";
}
