// verify_dperp_exact.cpp — Independent Zero-Symmetry Exact Verifier for Release #180 (GF(49) HSO Codes)
// Field: GF(49) = F_7[w]/(w^2 + 6w + 3), index = a0 + 7*a1, Frobenius conjugation x -> x^7.
// Verifies with ZERO automorphism/cyclic/QT symmetry assumptions:
//   1. Exact full rank r over GF(49)
//   2. Exact Hermitian self-orthogonality: G * G^dagger == 0
//   3. Exact lossless 60-bit meet-in-the-middle proof that no weight-(< d) dual codeword exists
//   4. Exact verification of the bundled weight-d dual witness codeword (proving d^perp == d exactly)
//   5. Two fail-closed negative mutation controls (HSO break + duplicate-column distance collapse).

#include <algorithm>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <regex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

using namespace std;

static uint8_t ADD49[49][49], SUB49[49][49], MUL49[49][49], INV49[49], CONJ49[49];

static void init_gf49() {
    for (int a = 0; a < 49; ++a) {
        int a0 = a % 7, a1 = a / 7;
        for (int b = 0; b < 49; ++b) {
            int b0 = b % 7, b1 = b / 7;
            ADD49[a][b] = uint8_t(((a0 + b0) % 7) + 7 * ((a1 + b1) % 7));
            SUB49[a][b] = uint8_t(((a0 - b0 + 7) % 7) + 7 * ((a1 - b1 + 7) % 7));
            int c0 = (a0 * b0 + 4 * a1 * b1) % 7;
            int c1 = (a0 * b1 + a1 * b0 + a1 * b1) % 7;
            MUL49[a][b] = uint8_t(c0 + 7 * c1);
        }
    }
    INV49[0] = 0;
    for (int a = 1; a < 49; ++a) {
        for (int b = 1; b < 49; ++b)
            if (MUL49[a][b] == 1) { INV49[a] = uint8_t(b); break; }
        assert(INV49[a] != 0);
    }
    for (int a = 0; a < 49; ++a) {
        uint8_t p = 1;
        for (int i = 0; i < 7; ++i) p = MUL49[p][a];
        CONJ49[a] = p;
    }
}

static inline uint64_t hash64(uint64_t x) {
    x ^= x >> 30; x *= 0xbf58476d1ce4e5b9ULL;
    x ^= x >> 27; x *= 0x94d049bb133111ebULL;
    x ^= x >> 31; return x;
}

static inline uint64_t pack_canon(const uint8_t* __restrict__ v, int r) {
    uint8_t v0 = v[0];
    if (__builtin_expect(v0 != 0, 1)) {
        const uint8_t* __restrict__ mi = MUL49[INV49[v0]];
        uint64_t key = 1;
        for (int i = 1; i < r; ++i) key = (key << 6) | mi[v[i]];
        return key;
    }
    int first = -1;
    for (int i = 1; i < r; ++i) if (v[i]) { first = i; break; }
    if (first < 0) return 0;
    const uint8_t* __restrict__ mi = MUL49[INV49[v[first]]];
    uint64_t key = 0;
    for (int i = 0; i < r; ++i) key = (key << 6) | mi[v[i]];
    return key;
}

static bool check_hso(const vector<vector<uint8_t>>& G) {
    int r = (int)G.size(), n = (int)G[0].size();
    for (int i = 0; i < r; ++i)
        for (int j = i; j < r; ++j) {
            uint8_t s = 0;
            for (int c = 0; c < n; ++c) s = ADD49[s][MUL49[G[i][c]][CONJ49[G[j][c]]]];
            if (s != 0) return false;
        }
    return true;
}

static int compute_rank(vector<vector<uint8_t>> M) {
    int r = (int)M.size(), n = (int)M[0].size(), rk = 0;
    for (int col = 0; col < n && rk < r; ++col) {
        int piv = -1;
        for (int i = rk; i < r; ++i) if (M[i][col]) { piv = i; break; }
        if (piv < 0) continue;
        swap(M[rk], M[piv]);
        uint8_t inv = INV49[M[rk][col]];
        for (int c = col; c < n; ++c) M[rk][c] = MUL49[M[rk][c]][inv];
        for (int i = 0; i < r; ++i) {
            if (i == rk || !M[i][col]) continue;
            uint8_t f = M[i][col];
            for (int c = col; c < n; ++c) M[i][c] = SUB49[M[i][c]][MUL49[f][M[rk][c]]];
        }
        ++rk;
    }
    return rk;
}

static bool check_witness(const vector<vector<uint8_t>>& G, const vector<int>& sup, const vector<uint8_t>& vals) {
    int r = (int)G.size(), n = (int)G[0].size();
    if (sup.size() != vals.size() || sup.empty()) return false;
    for (size_t i = 0; i < sup.size(); ++i) {
        if (sup[i] < 0 || sup[i] >= n || vals[i] == 0 || vals[i] >= 49) return false;
        for (size_t j = i + 1; j < sup.size(); ++j) if (sup[i] == sup[j]) return false;
    }
    for (int i = 0; i < r; ++i) {
        uint8_t s = 0;
        for (size_t j = 0; j < sup.size(); ++j) s = ADD49[s][MUL49[G[i][sup[j]]][CONJ49[vals[j]]]];
        if (s != 0) return false;
    }
    return true;
}

static int exact_dperp_zero_sym(const vector<vector<uint8_t>>& G, int target_d, int nthreads) {
    int r = (int)G.size(), n = (int)G[0].size();
    assert(r <= 10 && n <= 48);
    uint8_t cols[48][10];
    uint8_t col_mul[48][49][10];
    for (int j = 0; j < n; ++j) {
        for (int i = 0; i < r; ++i) cols[j][i] = G[i][j];
        for (int c = 1; c < 49; ++c)
            for (int i = 0; i < r; ++i) col_mul[j][c][i] = MUL49[c][cols[j][i]];
    }
    vector<uint64_t> s1;
    for (int i = 0; i < n; ++i) {
        uint64_t k = pack_canon(cols[i], r);
        if (k == 0) return 1;
        for (uint64_t x : s1) if (x == k) return 2;
        s1.push_back(k);
    }
    const uint32_t M2 = (1U << 19) - 1;
    vector<uint64_t> ht2(M2 + 1, 0);
    auto ht2_insert = [&](uint64_t k) -> bool {
        uint32_t idx = uint32_t(hash64(k)) & M2;
        while (true) {
            if (ht2[idx] == 0) { ht2[idx] = k; return false; }
            if (ht2[idx] == k) return true;
            idx = (idx + 1) & M2;
        }
    };
    auto ht2_contains = [&](uint64_t k) -> bool {
        uint32_t idx = uint32_t(hash64(k)) & M2;
        while (true) {
            if (ht2[idx] == 0) return false;
            if (ht2[idx] == k) return true;
            idx = (idx + 1) & M2;
        }
    };
    for (uint64_t k : s1) ht2_insert(k);
    uint8_t tmp[10], tmp2[10];
    for (int i = 0; i < n; ++i)
        for (int j = i + 1; j < n; ++j)
            for (int a = 1; a < 49; ++a) {
                for (int t = 0; t < r; ++t) tmp[t] = ADD49[cols[i][t]][col_mul[j][a][t]];
                if (ht2_contains(pack_canon(tmp, r))) return 3;
            }
    if (target_d <= 4) return 4;
    fill(ht2.begin(), ht2.end(), 0);
    for (int i = 0; i < n; ++i)
        for (int j = i + 1; j < n; ++j)
            for (int a = 1; a < 49; ++a) {
                for (int t = 0; t < r; ++t) tmp[t] = ADD49[cols[i][t]][col_mul[j][a][t]];
                if (ht2_insert(pack_canon(tmp, r))) return 4;
            }
    if (target_d <= 5) return 5;
    for (int i = 0; i < n; ++i)
        for (int j = i + 1; j < n; ++j)
            for (int a = 1; a < 49; ++a) {
                for (int t = 0; t < r; ++t) tmp[t] = ADD49[cols[i][t]][col_mul[j][a][t]];
                for (int k = j + 1; k < n; ++k)
                    for (int b = 1; b < 49; ++b) {
                        for (int t = 0; t < r; ++t) tmp2[t] = ADD49[tmp[t]][col_mul[k][b][t]];
                        if (ht2_contains(pack_canon(tmp2, r))) return 5;
                    }
            }
    if (target_d <= 6) return 6;

    const size_t SZ3 = (n <= 26) ? (1ULL << 24) : (1ULL << 25);
    const uint32_t M3 = uint32_t(SZ3 - 1);
    const uint32_t BMASK = (1U << 27) - 1;
    vector<uint64_t> ht3(SZ3, 0);
    vector<uint64_t> bloom(1ULL << 21, 0ULL);
    for (int i = 0; i < n; ++i)
        for (int j = i + 1; j < n; ++j)
            for (int a = 1; a < 49; ++a) {
                for (int t = 0; t < r; ++t) tmp[t] = ADD49[cols[i][t]][col_mul[j][a][t]];
                for (int k = j + 1; k < n; ++k)
                    for (int b = 1; b < 49; ++b) {
                        for (int t = 0; t < r; ++t) tmp2[t] = ADD49[tmp[t]][col_mul[k][b][t]];
                        uint64_t key = pack_canon(tmp2, r);
                        uint64_t h = hash64(key);
                        uint32_t b1 = uint32_t(h) & BMASK;
                        uint32_t b2 = uint32_t(h >> 27) & BMASK;
                        bloom[b1 >> 6] |= (1ULL << (b1 & 63));
                        bloom[b2 >> 6] |= (1ULL << (b2 & 63));
                        uint32_t idx = uint32_t(h) & M3;
                        while (true) {
                            if (ht3[idx] == 0) { ht3[idx] = key; break; }
                            if (ht3[idx] == key) return 6;
                            idx = (idx + 1) & M3;
                        }
                    }
            }
    if (target_d <= 7) return 7;

    vector<pair<int,int>> pairs;
    for (int i = 0; i < n; ++i)
        for (int j = i + 1; j < n; ++j)
            if (j + 2 < n) pairs.push_back({i, j});
    atomic<size_t> next_job{0};
    atomic<bool> found_w7{false};
    auto worker = [&]() {
        uint8_t t1[10], t2[10], t3[10];
        while (!found_w7.load(memory_order_relaxed)) {
            size_t job = next_job.fetch_add(1, memory_order_relaxed);
            if (job >= pairs.size()) break;
            int i = pairs[job].first, j = pairs[job].second;
            const uint8_t* ci = cols[i];
            for (int a = 1; a < 49 && !found_w7.load(memory_order_relaxed); ++a) {
                const uint8_t* cja = col_mul[j][a];
                for (int t = 0; t < r; ++t) t1[t] = ADD49[ci[t]][cja[t]];
                for (int k = j + 1; k < n; ++k) {
                    for (int b = 1; b < 49; ++b) {
                        const uint8_t* ckb = col_mul[k][b];
                        for (int t = 0; t < r; ++t) t2[t] = ADD49[t1[t]][ckb[t]];
                        for (int l = k + 1; l < n; ++l) {
                            for (int c = 1; c < 49; ++c) {
                                const uint8_t* clc = col_mul[l][c];
                                for (int t = 0; t < r; ++t) t3[t] = ADD49[t2[t]][clc[t]];
                                uint64_t key = pack_canon(t3, r);
                                uint64_t h = hash64(key);
                                uint32_t b1 = uint32_t(h) & BMASK;
                                if (!((bloom[b1 >> 6] >> (b1 & 63)) & 1ULL)) continue;
                                uint32_t b2 = uint32_t(h >> 27) & BMASK;
                                if (!((bloom[b2 >> 6] >> (b2 & 63)) & 1ULL)) continue;
                                uint32_t idx = uint32_t(h) & M3;
                                while (true) {
                                    uint64_t v = ht3[idx];
                                    if (v == 0) break;
                                    if (v == key) { found_w7.store(true, memory_order_relaxed); return; }
                                    idx = (idx + 1) & M3;
                                }
                            }
                        }
                    }
                }
            }
        }
    };
    vector<thread> pool;
    for (int t = 0; t < nthreads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();
    return found_w7.load() ? 7 : 8;
}

static vector<int> parse_int_array(const string& txt, const string& key) {
    size_t p = txt.find("\"" + key + "\"");
    assert(p != string::npos);
    p = txt.find("[", p);
    size_t q = txt.find("]", p);
    string sub = txt.substr(p + 1, q - p - 1);
    vector<int> out;
    int cur = -1;
    for (char ch : sub) {
        if (ch >= '0' && ch <= '9') cur = (cur < 0 ? 0 : cur * 10) + (ch - '0');
        else if (cur >= 0) { out.push_back(cur); cur = -1; }
    }
    if (cur >= 0) out.push_back(cur);
    return out;
}

static bool load_code_json(const string& path, string& cid, int& n, int& r, int& d_cl,
                           vector<vector<uint8_t>>& G, vector<int>& w_sup, vector<uint8_t>& w_vals) {
    ifstream in(path);
    if (!in) return false;
    string txt((istreambuf_iterator<char>(in)), istreambuf_iterator<char>());
    smatch m;
    if (regex_search(txt, m, regex(R"RE("id"\s*:\s*"([^"]+)")RE"))) cid = m[1];
    if (regex_search(txt, m, regex(R"RE("n"\s*:\s*(\d+))RE"))) n = stoi(m[1]);
    if (regex_search(txt, m, regex(R"RE("k_hso"\s*:\s*(\d+))RE"))) r = stoi(m[1]);
    if (regex_search(txt, m, regex(R"RE("d_perp"\s*:\s*(\d+))RE"))) d_cl = stoi(m[1]);
    w_sup = parse_int_array(txt, "support");
    auto wv = parse_int_array(txt, "values");
    w_vals.assign(wv.begin(), wv.end());

    size_t gpos = txt.find("\"G\"");
    if (gpos == string::npos) return false;
    size_t p = txt.find("[", gpos);
    G.clear();
    int depth = 0, cur = -1;
    vector<uint8_t> row;
    for (size_t i = p; i < txt.size(); ++i) {
        char ch = txt[i];
        if (ch == '[') { ++depth; if (depth == 2) row.clear(); }
        else if (ch == ']') {
            if (cur >= 0) { row.push_back(uint8_t(cur)); cur = -1; }
            if (depth == 2) G.push_back(row);
            --depth;
            if (depth == 0) break;
        } else if (ch >= '0' && ch <= '9') {
            cur = (cur < 0 ? 0 : cur * 10) + (ch - '0');
        } else if (cur >= 0) {
            row.push_back(uint8_t(cur)); cur = -1;
        }
    }
    return (int)G.size() == r && r > 0 && (int)G[0].size() == n;
}

int main(int argc, char** argv) {
    init_gf49();
    int nthreads = (argc >= 2) ? atoi(argv[1]) : max(1u, min(12u, thread::hardware_concurrency()));
    vector<string> files = {
        "codes/q7_13_3_d6.json",
        "codes/q7_21_5_d8.json",
        "codes/q7_33_15_d8.json",
        "codes/q7_35_17_d8.json",
    };
    auto t_all = chrono::steady_clock::now();
    vector<vector<uint8_t>> first_G;
    int first_d = 0;
    for (const auto& fp : files) {
        string cid; int n = 0, r = 0, d_cl = 0;
        vector<vector<uint8_t>> G;
        vector<int> w_sup; vector<uint8_t> w_vals;
        if (!load_code_json(fp, cid, n, r, d_cl, G, w_sup, w_vals)) {
            cerr << "FAIL load " << fp << "\n"; return 2;
        }
        auto t0 = chrono::steady_clock::now();
        bool hso = check_hso(G);
        int rk = compute_rank(G);
        bool wit = ((int)w_sup.size() == d_cl) && check_witness(G, w_sup, w_vals);
        int d_ex = exact_dperp_zero_sym(G, d_cl, nthreads);
        double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
        printf("  [EXACT] %-12s | [[%2d, %2d, %d]]_7 (r=%d) | HSO=%s rank=%d/%d d_perp=%d wit=%s | %.2fs\n",
               cid.c_str(), n, n - 2 * r, d_cl, r, hso ? "OK" : "FAIL", rk, r, d_ex, wit ? "OK" : "FAIL", el);
        fflush(stdout);
        if (!hso || rk != r || !wit || d_ex != d_cl) {
            cerr << "VERIFICATION FAILED on " << cid << "\n";
            return 3;
        }
        if (first_G.empty()) { first_G = G; first_d = d_cl; }
    }
    auto G_mut1 = first_G;
    G_mut1.back().back() = ADD49[G_mut1.back().back()][1];
    if (check_hso(G_mut1)) { cerr << "FAIL negative control 1\n"; return 4; }
    auto G_mut2 = first_G;
    for (auto& row : G_mut2) row[1] = row[0];
    if (exact_dperp_zero_sym(G_mut2, first_d, 2) != 2) { cerr << "FAIL negative control 2\n"; return 5; }
    double tot = chrono::duration<double>(chrono::steady_clock::now() - t_all).count();
    printf("[VERIFY PASS] ALL %zu/%zu CODES ZERO-SYMMETRY EXACTLY VERIFIED (exact d^perp == d) + 2/2 NEGATIVE CONTROLS PASS (%.2fs)\n",
           files.size(), files.size(), tot);
    return 0;
}
