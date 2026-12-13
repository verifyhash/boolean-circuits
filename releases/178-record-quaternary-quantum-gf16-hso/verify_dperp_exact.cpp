// verify_dperp_exact.cpp — Standalone Zero-Symmetry Exact Verifier for GF(16) HSO Codes
// Compiles with: g++ -O3 -march=native -std=c++20 verify_dperp_exact.cpp -o verify_dperp_exact
// Reads codes/index.json and all 13 codes/*.json files with zero CLI arguments.
// Independently certifies (with ZERO symmetry assumptions):
//   1. Exact full row rank k over GF(16) = GF(2)[alpha]/(alpha^4 + alpha + 1).
//   2. Exact Hermitian self-orthogonality G * G^dagger == 0 (conjugation x -> x^4).
//   3. Exact dual minimum distance d^perp = d(C^{perp_H}) == d via exhaustive
//      meet-in-the-middle over all combinations of columns of H = G^(4) (no codeword
//      of weight < d) paired with verification of the explicit weight-d witness c* in C^{perp_H} \ C.
//   4. Fail-closed negative controls (matrix perturbation + truncated-rank dual weight drop).
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

static uint8_t MUL16[16][16], INV16[16], CONJ16[16], BYTE_MUL16[16][256];

static void init_gf16() {
    for (int a = 0; a < 16; ++a) {
        for (int b = 0; b < 16; ++b) {
            uint8_t r = 0, aa = (uint8_t)a, bb = (uint8_t)b;
            for (int i = 0; i < 4; ++i) {
                if (bb & 1) r ^= aa;
                bool hi = (aa & 8) != 0;
                aa = (uint8_t)((aa << 1) & 15);
                if (hi) aa ^= 3;
                bb >>= 1;
            }
            MUL16[a][b] = r;
        }
    }
    INV16[0] = 0;
    for (int a = 1; a < 16; ++a)
        for (int b = 1; b < 16; ++b)
            if (MUL16[a][b] == 1) { INV16[a] = (uint8_t)b; break; }
    for (int a = 0; a < 16; ++a) {
        uint8_t a2 = MUL16[a][a];
        CONJ16[a] = MUL16[a2][a2];
    }
    for (int c = 0; c < 16; ++c)
        for (int b = 0; b < 256; ++b)
            BYTE_MUL16[c][b] = (uint8_t)(MUL16[c][b & 15] | (MUL16[c][(b >> 4) & 15] << 4));
}

static inline uint64_t scale64(uint64_t w, uint8_t c, int nb) {
    uint64_t r = 0;
    const uint8_t* t = BYTE_MUL16[c];
    for (int i = 0; i < nb; ++i) r |= (uint64_t)t[(w >> (8 * i)) & 0xFF] << (8 * i);
    return r;
}

static inline uint64_t canon64(uint64_t w, int nb) {
    if (!w) return 0;
    int pos = __builtin_ctzll(w) & ~3;
    uint8_t lead = (uint8_t)((w >> pos) & 15);
    return (lead == 1) ? w : scale64(w, INV16[lead], nb);
}

struct FlatSet {
    uint64_t mask;
    vector<uint64_t> keys;
    vector<uint8_t> used;

    explicit FlatSet(uint64_t pow2) : mask(pow2 - 1), keys(pow2, 0), used(pow2, 0) {}

    static inline uint64_t h64(uint64_t k) {
        k ^= k >> 33;
        k *= 0xff51afd7ed558ccdULL;
        k ^= k >> 33;
        return k;
    }

    inline bool insert_check(uint64_t k) {
        uint64_t idx = h64(k) & mask;
        while (used[idx]) {
            if (keys[idx] == k) return true;
            idx = (idx + 1) & mask;
        }
        used[idx] = 1;
        keys[idx] = k;
        return false;
    }

    inline bool contains(uint64_t k) const {
        uint64_t idx = h64(k) & mask;
        while (used[idx]) {
            if (keys[idx] == k) return true;
            idx = (idx + 1) & mask;
        }
        return false;
    }
};

static int compute_rank(vector<vector<uint8_t>> M) {
    int k = (int)M.size(), n = (int)M[0].size(), r = 0;
    for (int col = 0; col < n && r < k; ++col) {
        int piv = -1;
        for (int i = r; i < k; ++i) if (M[i][col]) { piv = i; break; }
        if (piv < 0) continue;
        swap(M[r], M[piv]);
        uint8_t inv = INV16[M[r][col]];
        for (int j = col; j < n; ++j) M[r][j] = MUL16[M[r][j]][inv];
        for (int i = r + 1; i < k; ++i) {
            uint8_t f = M[i][col];
            if (f) for (int j = col; j < n; ++j) M[i][j] ^= MUL16[f][M[r][j]];
        }
        r++;
    }
    return r;
}

static bool check_hso(const vector<vector<uint8_t>>& G) {
    int k = (int)G.size(), n = (int)G[0].size();
    for (int i = 0; i < k; ++i)
        for (int j = i; j < k; ++j) {
            uint8_t s = 0;
            for (int t = 0; t < n; ++t) s ^= MUL16[G[i][t]][CONJ16[G[j][t]]];
            if (s != 0) return false;
        }
    return true;
}

static bool check_witness(const vector<vector<uint8_t>>& G, const vector<uint8_t>& w, int expected_d) {
    int k = (int)G.size(), n = (int)G[0].size();
    if ((int)w.size() != n) return false;
    int wt = 0;
    for (uint8_t x : w) if (x) wt++;
    if (wt != expected_d) return false;
    for (int i = 0; i < k; ++i) {
        uint8_t s = 0;
        for (int j = 0; j < n; ++j) s ^= MUL16[CONJ16[G[i][j]]][w[j]];
        if (s != 0) return false;
    }
    auto ext = G;
    ext.push_back(w);
    return compute_rank(ext) == k + 1;
}

// Exhaustive zero-symmetry certification that d(C^{perp_H}) >= target_d (supports target_d <= 8)
static int certify_min_dual_distance(const vector<vector<uint8_t>>& G, int target_d) {
    int k = (int)G.size(), n = (int)G[0].size();
    int nb = (k + 1) / 2;
    uint64_t sc[80][16];
    for (int j = 0; j < n; ++j) {
        uint64_t col = 0;
        for (int i = 0; i < k; ++i) col |= ((uint64_t)CONJ16[G[i][j]]) << (4 * i);
        if (col == 0) return 1;
        sc[j][0] = 0; sc[j][1] = col;
        for (int c = 2; c < 16; ++c) sc[j][c] = scale64(col, (uint8_t)c, nb);
    }

    // Weight 1, 2, 3, 4: full w<=2 hash set
    uint64_t w2_need = (uint64_t)(n + (n * (n - 1) / 2) * 15);
    uint64_t w2_sz = 1024;
    while (w2_sz < w2_need * 3) w2_sz <<= 1;
    FlatSet s2(w2_sz);

    for (int i = 0; i < n; ++i)
        if (s2.insert_check(canon64(sc[i][1], nb))) return 2;
    if (target_d <= 3) return 3;

    for (int i = 0; i < n; ++i) {
        uint64_t ci = sc[i][1];
        for (int j = i + 1; j < n; ++j) {
            for (int c = 1; c < 16; ++c) {
                uint64_t s = ci ^ sc[j][c];
                if (s == 0) return 2;
                if (s2.insert_check(canon64(s, nb))) return 4;
            }
        }
    }
    if (target_d <= 5) return 5;

    // Weight 5: probe ALL weight-3 combinations against full w<=2 set
    for (int i1 = 0; i1 < n; ++i1) {
        uint64_t c1 = sc[i1][1];
        for (int i2 = i1 + 1; i2 < n; ++i2) {
            for (int a2 = 1; a2 < 16; ++a2) {
                uint64_t s12 = c1 ^ sc[i2][a2];
                for (int i3 = i2 + 1; i3 < n; ++i3) {
                    for (int a3 = 1; a3 < 16; ++a3) {
                        uint64_t s = s12 ^ sc[i3][a3];
                        if (s == 0) return 3;
                        if (s2.contains(canon64(s, nb))) return 5;
                    }
                }
            }
        }
    }
    if (target_d <= 6) return 6;

    // Weight 6: full weight-3 hash set (zero symmetry!)
    uint64_t w3_need = (uint64_t)n * (n - 1) * (n - 2) / 6ULL * 225ULL;
    uint64_t w3_sz = 4096;
    while (w3_sz < w3_need * 2 + w3_need / 2) w3_sz <<= 1;
    FlatSet s3(w3_sz);

    for (int i1 = 0; i1 < n; ++i1) {
        uint64_t c1 = sc[i1][1];
        for (int i2 = i1 + 1; i2 < n; ++i2) {
            for (int a2 = 1; a2 < 16; ++a2) {
                uint64_t s12 = c1 ^ sc[i2][a2];
                for (int i3 = i2 + 1; i3 < n; ++i3) {
                    for (int a3 = 1; a3 < 16; ++a3) {
                        uint64_t s = s12 ^ sc[i3][a3];
                        if (s == 0) return 3;
                        if (s3.insert_check(canon64(s, nb))) return 6;
                    }
                }
            }
        }
    }
    if (target_d <= 7) return 7;

    // Weight 7: probe ALL weight-4 combinations against full weight-3 set (zero symmetry!)
    for (int i1 = 0; i1 < n; ++i1) {
        uint64_t c1 = sc[i1][1];
        for (int i2 = i1 + 1; i2 < n; ++i2) {
            for (int a2 = 1; a2 < 16; ++a2) {
                uint64_t s12 = c1 ^ sc[i2][a2];
                for (int i3 = i2 + 1; i3 < n; ++i3) {
                    for (int a3 = 1; a3 < 16; ++a3) {
                        uint64_t s123 = s12 ^ sc[i3][a3];
                        for (int i4 = i3 + 1; i4 < n; ++i4) {
                            for (int a4 = 1; a4 < 16; ++a4) {
                                uint64_t s = s123 ^ sc[i4][a4];
                                if (s3.contains(canon64(s, nb))) return 7;
                            }
                        }
                    }
                }
            }
        }
    }
    return 8;
}

// Minimal JSON extractors for our clean schema
static string read_file_str(const string& path) {
    ifstream fin(path);
    if (!fin) { cerr << "Cannot open " << path << "\n"; exit(1); }
    return string((istreambuf_iterator<char>(fin)), istreambuf_iterator<char>());
}

static vector<string> extract_index_files(const string& idx_json) {
    vector<string> files;
    size_t pos = 0;
    while ((pos = idx_json.find("\"file\"", pos)) != string::npos) {
        pos = idx_json.find(':', pos);
        pos = idx_json.find('"', pos);
        size_t end = idx_json.find('"', pos + 1);
        files.push_back(idx_json.substr(pos + 1, end - pos - 1));
        pos = end + 1;
    }
    return files;
}

static int extract_int_field(const string& s, const string& key) {
    auto pos = s.find("\"" + key + "\"");
    if (pos == string::npos) { cerr << "Missing key " << key << "\n"; exit(1); }
    pos = s.find(':', pos) + 1;
    while (pos < s.size() && !isdigit((unsigned char)s[pos]) && s[pos] != '-') pos++;
    return stoi(s.substr(pos));
}

static string extract_str_field(const string& s, const string& key) {
    auto pos = s.find("\"" + key + "\"");
    if (pos == string::npos) return "";
    pos = s.find(':', pos);
    pos = s.find('"', pos);
    size_t end = s.find('"', pos + 1);
    return s.substr(pos + 1, end - pos - 1);
}

static vector<vector<uint8_t>> extract_matrix(const string& s, const string& key) {
    auto pos = s.find("\"" + key + "\"");
    pos = s.find('[', pos);
    vector<vector<uint8_t>> M;
    int depth = 0;
    vector<uint8_t> cur;
    for (size_t i = pos; i < s.size(); ++i) {
        char c = s[i];
        if (c == '[') { depth++; if (depth == 2) cur.clear(); }
        else if (c == ']') { if (depth == 2) M.push_back(cur); depth--; if (depth == 0) break; }
        else if (depth == 2 && isdigit((unsigned char)c)) {
            int val = 0;
            while (i < s.size() && isdigit((unsigned char)s[i])) { val = val * 10 + (s[i] - '0'); i++; }
            i--;
            cur.push_back((uint8_t)val);
        }
    }
    return M;
}

static vector<uint8_t> extract_vec(const string& s, const string& key) {
    auto pos = s.find("\"" + key + "\"");
    pos = s.find('[', pos);
    vector<uint8_t> v;
    for (size_t i = pos + 1; i < s.size(); ++i) {
        if (s[i] == ']') break;
        if (isdigit((unsigned char)s[i])) {
            int val = 0;
            while (i < s.size() && isdigit((unsigned char)s[i])) { val = val * 10 + (s[i] - '0'); i++; }
            i--;
            v.push_back((uint8_t)val);
        }
    }
    return v;
}

int main() {
    init_gf16();
    auto t_start = chrono::steady_clock::now();
    string idx_s = read_file_str("codes/index.json");
    auto files = extract_index_files(idx_s);
    if (files.size() != 13) {
        cerr << "Expected 13 code files in codes/index.json, got " << files.size() << "\n";
        return 1;
    }

    vector<vector<uint8_t>> sample_G;
    for (const auto& rel : files) {
        auto t0 = chrono::steady_clock::now();
        string js = read_file_str(rel);
        string cid = extract_str_field(js, "id");
        int n = extract_int_field(js, "n");
        int k = extract_int_field(js, "k_classical");
        int d = extract_int_field(js, "d");
        auto G = extract_matrix(js, "G");
        auto wit = extract_vec(js, "dual_witness");

        if ((int)G.size() != k || (int)G[0].size() != n) {
            cerr << "[FAIL] " << cid << ": dimension mismatch\n";
            return 1;
        }
        if (compute_rank(G) != k || !check_hso(G)) {
            cerr << "[FAIL] " << cid << ": rank or HSO check failed\n";
            return 1;
        }
        int d_lb = certify_min_dual_distance(G, d);
        bool wit_ok = check_witness(G, wit, d);
        if (d_lb != d || !wit_ok) {
            cerr << "[FAIL] " << cid << ": exact d_lb=" << d_lb << " expected=" << d << " wit_ok=" << wit_ok << "\n";
            return 1;
        }
        if (n == 20 && k == 5) sample_G = G;
        double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
        printf("[OK] %s: HSO [%d,%d]_16 -> pure [[%d,%d,%d]]_4 (zero-symmetry exact: no wt<%d; witness in C^perp_H\\C wt=%d; %.3fs)\n",
               cid.c_str(), n, k, n, n - 2 * k, d, d, d, el);
    }

    // Fail-closed negative controls
    auto G_mut = sample_G;
    G_mut[0][0] ^= 1;
    if (check_hso(G_mut)) {
        cerr << "[FAIL] Negative control 1 (HSO perturbation) was not caught!\n";
        return 1;
    }
    auto G_trunc = sample_G;
    G_trunc.pop_back();
    int d_trunc = certify_min_dual_distance(G_trunc, 5);
    if (d_trunc >= 5) {
        cerr << "[FAIL] Negative control 2 (row truncation) unexpectedly kept d>=5!\n";
        return 1;
    }
    printf("[OK] Negative controls (2/2): HSO perturbation rejected; truncated [20,4]_16 dual codeword of weight <=%d detected.\n", d_trunc);

    double total_el = chrono::duration<double>(chrono::steady_clock::now() - t_start).count();
    printf("[VERIFY PASS] All 13 GF(16) HSO codes exhaustively certified (zero-symmetry exact d^perp) in %.3fs.\n", total_el);
    return 0;
}
