// SPDX-License-Identifier: GPL-3.0-only
#include "decoder.h"
#include <fcitx-utils/utf8.h>
#include <algorithm>
#include <bit>
#include <map>
#include <sstream>
#include <stdexcept>

namespace tsuanlo {
using namespace std;

namespace {
constexpr unsigned MaxCount = 255;
constexpr size_t BeamWidth = 5; // Keep one candidate page of alternative paths.
constexpr size_t CompletionLimit = 10;

struct Path {
    int cost;
    size_t word;
    const Path *previous;
};

// Only extend finalized frames. Back pointers let long inputs share prefixes.
void offer(vector<Path> &paths, Path path, size_t limit) {
    if (paths.size() == limit && path.cost >= paths.back().cost) return;
    auto pos = upper_bound(paths.begin(), paths.end(), path.cost,
                           [](int cost, const Path &p) { return cost < p.cost; });
    paths.insert(pos, path);
    if (paths.size() > limit) paths.pop_back();
}

bool isHanzi(const string &word, size_t length) {
    if (fcitx::utf8::lengthValidated(word) != length) return false;
    for (auto c : fcitx::utf8::MakeUTF8CharRange(word)) {
        if (!(0x3400 <= c && c <= 0x9fff) && !(0x20000 <= c && c <= 0x323af))
            return false;
    }
    return true;
}
} // namespace

Decoder::Decoder(istream &sounds, istream &words, istream &priority,
                 istream &personal, istream &history) {
    string code, text, line;
    while (sounds >> code >> text) sounds_[code] = text;
    map<pair<string, string>, int> weights;
    map<pair<string, string>, unordered_set<string>> contexts;
    while (getline(priority, line)) {
        istringstream row(line);
        int weight;
        if (!(row >> code >> text >> weight)) continue;
        weights[{code, text}] = clamp(weight, 0, 16);
        string before;
        while (row >> before) contexts[{code, text}].insert(before);
    }

    // Personal entries come first. Malformed lines cannot shift later fields.
    while (getline(personal, line)) {
        istringstream row(line);
        string extra;
        if (!(row >> code >> text) || row >> extra || code.size() > 96) continue;
        Conversion parsed;
        auto ends = parse(code, parsed);
        if (parsed.complete && isHanzi(text, ends.size() - 1))
            words_.push_back({code, text, ends.size() - 1, 18, true});
    }
    const size_t personalSize = words_.size();
    while (words >> code >> text) {
        auto it = weights.find({code, text});
        words_.push_back({code, text, fcitx::utf8::length(text),
                          it == weights.end() ? 0 : it->second, false});
        if (it != weights.end()) weights.erase(it);
    }
    if (sounds_.empty() || words_.size() == personalSize)
        throw runtime_error("Minnan Typing E3: missing dictionary data");
    // Also admit annotated readings that are absent from the web dictionary.
    for (const auto &[entry, score] : weights) {
        const auto &[key, word] = entry;
        words_.push_back({key, word, fcitx::utf8::length(word), score, false});
    }

    stable_sort(words_.begin(), words_.end(),
                [](const Word &a, const Word &b) { return a.code < b.code; });
    int rank = 0;
    string_view previous;
    for (auto &word : words_) {
        longest_ = max(longest_, word.code.size());
        if (word.code != previous) rank = 0;
        if (!word.personal) {
            // Prefer common readings without losing the dictionary's tie order.
            if (word.priority == 0) word.priority -= 3 * min(5, rank);
            ++rank;
            if (word.priority > 0) {
                auto it = contexts.find({word.code, word.text});
                if (it != contexts.end())
                    preceding_.emplace(&word - words_.data(), move(it->second));
            }
        }
        previous = word.code;
    }

    while (getline(history, line)) {
        istringstream row(line);
        int count;
        string extra;
        if (!(row >> code >> text >> count) || row >> extra || count <= 0) continue;
        for (auto it = lowerBound(code); it != words_.end() && it->code == code; ++it) {
            if (it->text == text) {
                words_[it - words_.begin()].count = min<unsigned>(count, MaxCount);
                break;
            }
        }
    }
}

vector<Decoder::Word>::const_iterator Decoder::lowerBound(string_view code) const {
    return lower_bound(words_.begin(), words_.end(), code,
                       [](const Word &w, string_view key) { return w.code < key; });
}

// E3 tails cannot start a syllable. A leading consonant or an f/j marker
// at the cursor is a valid prefix but is not a boundary for exact matches.
vector<size_t> Decoder::parse(string_view keys, Conversion &result) const {
    vector<size_t> ends{0};
    for (size_t at = 0; at < keys.size();) {
        if (at) result.roman += '-';
        string code(keys.substr(at, 2));
        bool special = code.size() == 2 && (code[1] == 'f' || code[1] == 'j');
        if (at + 2 < keys.size() &&
            (special || string_view("aeiruvxy").find(keys[at+2]) != string_view::npos))
            code += keys[at+2];
        auto it = sounds_.find(code);
        if (special && code.size() == 2 && sounds_.contains(code.substr(0, 1))) {
            result.roman += sounds_.at(code.substr(0, 1)) +
                            (code[1] == 'f' ? "…nnh" : "…ngh");
            break;
        }
        if (it == sounds_.end()) {
            result.roman += "[" + string(keys.substr(at)) + "]";
            break;
        }
        result.roman += it->second;
        if (code.size() == 1) break;
        at += code.size();
        ends.push_back(at);
    }
    result.complete = !keys.empty() && ends.back() == keys.size();
    return ends;
}

Conversion Decoder::convert(string_view keys, bool personalized) const {
    Conversion result;
    if (keys.empty()) return result;
    const auto ends = parse(keys, result);
    auto cost = [&](const Path &prev, const Word &w) {
        int value = 40 - w.priority;
        if (personalized && w.count) value = 22 - int(bit_width(w.count));
        if (prev.previous) {
            auto it = preceding_.find(&w - words_.data());
            if (it != preceding_.end() && it->second.contains(words_[prev.word].text))
                value -= 24;
        }
        return prev.cost + value;
    };

    // Each edge covers complete syllables. Only the individual word length
    // is bounded by the dictionary, never the length of the whole sentence.
    vector<vector<Path>> frames(ends.size());
    frames[0].push_back({0, 0, nullptr});
    vector<size_t> direct, shorter;
    for (size_t end = 1; end < ends.size(); ++end) {
        for (size_t start = end; start-- > 0;) {
            auto code = keys.substr(ends[start], ends[end] - ends[start]);
            if (code.size() > longest_) break;
            if (frames[start].empty()) continue;
            for (auto it = lowerBound(code); it != words_.end() && it->code == code; ++it) {
                if (it->personal && !personalized) continue;
                size_t id = it - words_.begin();
                if (start == 0)
                    (ends[end] == keys.size() ? direct : shorter).push_back(id);
                for (const auto &prev : frames[start])
                    offer(frames[end], {cost(prev, *it), id, &prev}, BeamWidth);
            }
        }
    }

    // Binary search narrows each possible final word to a contiguous range.
    // Separate a missing tail from a prediction of additional syllables.
    vector<Path> tails, longer;
    const auto &full = frames.back();
    for (size_t start = ends.size(); start-- > 0;) {
        auto prefix = keys.substr(ends[start]);
        if (prefix.size() >= longest_) break;
        if (prefix.empty() || frames[start].empty()) continue;
        if (start && !direct.empty()) continue;
        size_t typed = ends.size() - 1 - start + !result.complete;
        for (auto it = lowerBound(prefix); it != words_.end() && it->code.starts_with(prefix); ++it) {
            if (it->code == prefix || (it->personal && !personalized)) continue;
            bool extends = it->syllables > typed;
            // The best preceding word can depend on how the last syllable
            // is completed, e.g. 會 before 落雨 rather than the homophone 的.
            size_t id = it - words_.begin();
            const auto *best = &frames[start].front();
            int score = cost(*best, *it);
            if (start && preceding_.contains(id)) {
                for (const auto &prev : frames[start]) {
                    int next = cost(prev, *it);
                    if (next < score) {
                        best = &prev;
                        score = next;
                    }
                }
            }
            score += 3 * int(it->code.size() - prefix.size());
            if (start && result.complete && !full.empty() && score > full.front().cost + 12)
                continue;
            offer(extends ? longer : tails, {score, id, best}, CompletionLimit);
        }
    }

    // Preserve access to every exact prefix, even when the sentence is wrong.
    auto preferred = [&](size_t a, size_t b) {
        const auto &x = words_[a], &y = words_[b];
        if (x.code.size() != y.code.size()) return x.code.size() > y.code.size();
        if (personalized && x.count != y.count) return x.count > y.count;
        return x.priority > y.priority;
    };
    stable_sort(direct.begin(), direct.end(), preferred);
    stable_sort(shorter.begin(), shorter.end(), preferred);
    unordered_set<string> seen;
    auto append = [&](Candidate item) {
        if (seen.insert(item.text).second) result.candidates.push_back(move(item));
    };
    auto single = [&](size_t id) {
        const auto &w = words_[id];
        append({w.text, w.code.size(), {id}});
    };
    auto sentence = [&](const Path &path) {
        Candidate item{"", keys.size(), {}};
        for (auto p = &path; p->previous; p = p->previous) item.words.push_back(p->word);
        reverse(item.words.begin(), item.words.end());
        for (auto id : item.words) item.text += words_[id].text;
        append(move(item));
    };
    if (!direct.empty() && !full.empty() && full.front().previous->previous)
        sentence(full.front()); // A split reading can outrank a rare exact word.
    for (size_t i = 0; i < min<size_t>(2, direct.size()); ++i) single(direct[i]);
    // For a valid two-key ending, prefer the literal reading unless a much
    // stronger multi-syllable match suggests an untyped third key.
    if (!tails.empty() && (!result.complete || full.empty() ||
                           tails.front().cost + 20 < full.front().cost))
        sentence(tails.front());
    if (result.complete && !full.empty()) sentence(full.front());
    if (direct.empty() && !longer.empty() && result.candidates.empty()) sentence(longer.front());
    if (!shorter.empty()) single(shorter.front());
    if (!tails.empty()) sentence(tails.front());
    if (!result.complete && ends.size() > 1)
        for (size_t i = 1; i < min<size_t>(3, tails.size()); ++i) sentence(tails[i]);
    if (!longer.empty()) sentence(longer.front());
    if (result.complete)
        for (const auto &p : full) sentence(p);
    for (auto id : direct) single(id);
    for (auto id : shorter) single(id);
    for (const auto &p : tails) sentence(p);
    for (const auto &p : longer) sentence(p);
    return result;
}

void Decoder::learn(const Candidate &choice) {
    for (auto id : choice.words) {
        auto &word = words_[id];
        word.count = min(MaxCount, word.count + 1);
    }
}

string Decoder::history() const {
    ostringstream out;
    for (const auto &word : words_)
        if (word.count) out << word.code << '\t' << word.text << '\t' << word.count << '\n';
    return out.str();
}

} // namespace tsuanlo
