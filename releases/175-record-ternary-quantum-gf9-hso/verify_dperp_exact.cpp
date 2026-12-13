// Standalone, Zero-Symmetry-Assumption Exact C++20 Parity-Check Verifier
// for the three GF(9)-linear Hermitian self-orthogonal codes in codes/*.txt.
//
// For each code C = [n, m]_9, independently verifies:
//   1. Exact Hermitian self-orthogonality G * G^dagger = 0 over GF(9) = F_3[i]/(i^2+1).
//   2. Full row rank rank_{GF(9)}(G) = m.
//   3. Exact zero-symmetry-assumption meet-in-the-middle proof that no nonzero
//      vector v in C^{perp_H} has Hamming weight w in {1, ..., d_dual - 1}.
//   4. Independent discovery and verification of a minimum-weight codeword
//      v* in C^{perp_H} \ C of exact Hamming weight d_dual, proving d(C^{perp_H}) = d_dual
//      and unconditional purity d(C) >= d(C^{perp_H}).
//   5. Negative control: truncating the last code to fewer rows produces a
//      detected low-weight dual codeword.
//
// Compile & run:
//   g++ -O3 -march=native -fopenmp -std=c++20 verify_dperp_exact.cpp -o verify_dperp_exact
//   ./verify_dperp_exact

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <omp.h>
#include <sstream>
#include <string>
#include <vector>

static uint8_t ADD9[9][9], SUB9[9][9], MUL9[9][9], CONJ9[9], INV9[9];
static uint64_t POW9[21];

static void init_gf9() {
    for (int x = 0; x < 9; ++x) {
        int ax = x % 3, bx = x / 3;
        CONJ9[x] = uint8_t(ax + 3 * ((3 - bx) % 3));
        for (int y = 0; y < 9; ++y) {
            int ay = y % 3, by = y / 3;
            ADD9[x][y] = uint8_t(((ax + ay) % 3) + 3 * ((bx + by) % 3));
            SUB9[x][y] = uint8_t(((ax - ay + 3) % 3) + 3 * ((bx - by + 3) % 3));
            int re = (ax * ay - bx * by) % 3; if (re < 0) re += 3;
            int im = (ax * by + bx * ay) % 3;
            MUL9[x][y] = uint8_t(re + 3 * im);
        }
    }
    INV9[0] = 0;
    for (int x = 1; x < 9; ++x)
        for (int y = 1; y < 9; ++y)
            if (MUL9[x][y] == 1) INV9[x] = uint8_t(y);
    POW9[0] = 1;
    for (int i = 1; i <= 20; ++i) POW9[i] = POW9[i - 1] * 9ULL;
}

struct VecArr { uint8_t v[20]; };

static inline uint64_t pack_base9(const VecArr& a, int mh) {
    uint64_t key = 0;
    for (int r = 0; r < mh; ++r) key += uint64_t(a.v[r]) * POW9[r];
    return key;
}

static inline uint64_t pack_neg_base9(const VecArr& a, int mh) {
    uint64_t key = 0;
    for (int r = 0; r < mh; ++r) key += uint64_t(SUB9[0][a.v[r]]) * POW9[r];
    return key;
}

static inline VecArr add_arr(const VecArr& a, const VecArr& b, int mh) {
    VecArr r;
    for (int i = 0; i < mh; ++i) r.v[i] = ADD9[a.v[i]][b.v[i]];
    return r;
}

struct HashMap64 {
    uint64_t mask;
    std::vector<uint64_t> keys;
    std::vector<uint8_t> vals;
    uint8_t empty_val;

    HashMap64(uint64_t sz, uint8_t ev) : mask(sz - 1), keys(sz, 0), vals(sz, ev), empty_val(ev) {}

    static inline uint64_t h64(uint64_t x) {
        x ^= x >> 30; x *= 0xbf58476d1ce4e5b9ULL;
        x ^= x >> 27; x *= 0x94d049bb133111ebULL;
        x ^= x >> 31; return x;
    }

    inline void insert_min(uint64_t k, uint8_t v) {
        uint64_t h = h64(k) & mask;
        while (vals[h] != empty_val) {
            if (keys[h] == k) { if (v < vals[h]) vals[h] = v; return; }
            h = (h + 1) & mask;
        }
        keys[h] = k; vals[h] = v;
    }

    inline uint8_t get_min(uint64_t k) const {
        uint64_t h = h64(k) & mask;
        while (vals[h] != empty_val) {
            if (keys[h] == k) return vals[h];
            h = (h + 1) & mask;
        }
        return empty_val;
    }
};

static std::vector<std::vector<uint8_t>> load_txt(const std::string& path) {
    std::ifstream ifs(path);
    if (!ifs) { std::fprintf(stderr, "Cannot open %s\n", path.c_str()); std::exit(1); }
    std::vector<std::vector<uint8_t>> G;
    std::string line;
    while (std::getline(ifs, line)) {
        if (line.empty() || line[0] == '#') continue;
        std::istringstream iss(line);
        std::vector<uint8_t> row;
        int x;
        while (iss >> x) row.push_back(uint8_t(x));
        if (!row.empty()) G.push_back(std::move(row));
    }
    return G;
}

static int gf9_rank(std::vector<std::vector<uint8_t>> M) {
    int mh = (int)M.size(), n = (int)M[0].size(), rk = 0;
    for (int c = 0; c < n && rk < mh; ++c) {
        int piv = -1;
        for (int r = rk; r < mh; ++r) if (M[r][c]) { piv = r; break; }
        if (piv < 0) continue;
        std::swap(M[rk], M[piv]);
        uint8_t invp = INV9[M[rk][c]];
        for (int j = c; j < n; ++j) M[rk][j] = MUL9[M[rk][j]][invp];
        for (int r = 0; r < mh; ++r) {
            if (r == rk || !M[r][c]) continue;
            uint8_t f = M[r][c];
            for (int j = c; j < n; ++j) M[r][j] = SUB9[M[r][j]][MUL9[f][M[rk][j]]];
        }
        ++rk;
    }
    return rk;
}

static bool check_gram(const std::vector<std::vector<uint8_t>>& G) {
    int mh = (int)G.size(), n = (int)G[0].size();
    for (int i = 0; i < mh; ++i)
        for (int j = i; j < mh; ++j) {
            uint8_t acc = 0;
            for (int c = 0; c < n; ++c) acc = ADD9[acc][MUL9[G[i][c]][CONJ9[G[j][c]]]];
            if (acc != 0) return false;
        }
    return true;
}

static bool find_weight_w(const VecArr C[9][64], int mh, int n, int w, int threads,
                          std::vector<std::pair<int, uint8_t>>& wit) {
    if (w == 1) {
        for (int i = 0; i < n; ++i)
            if (pack_base9(C[1][i], mh) == 0) { wit = {{i, 1}}; return true; }
        return false;
    }
    int wL = w / 2, wR = w - wL;
    uint64_t cL = 1;
    for (int k = 1; k <= wL; ++k) cL = cL * (uint64_t)(n - wR - k + 1) / (uint64_t)k;
    for (int k = 1; k < wL; ++k) cL *= 8ULL;
    uint64_t sz = 1024;
    while (sz < cL * 3ULL) sz <<= 1;
    HashMap64 HT(sz, 255);

    auto dfsL = [&](auto&& self, int d, int st, int last_i, const VecArr& acc) -> void {
        if (d == wL) { HT.insert_min(pack_base9(acc, mh), (uint8_t)last_i); return; }
        int lim = n - wR - (wL - d);
        for (int p = st; p <= lim; ++p) {
            if (d == 0) self(self, 1, p + 1, p, C[1][p]);
            else for (int s = 1; s <= 8; ++s) self(self, d + 1, p + 1, p, add_arr(acc, C[s][p], mh));
        }
    };
    VecArr z0{};
    dfsL(dfsL, 0, 0, 0, z0);

    std::atomic<bool> found{false};
    std::vector<std::pair<int, uint8_t>> right_hit;
    uint64_t target_key = 0;
    int hit_j0 = -1;

    #pragma omp parallel for schedule(dynamic, 1) num_threads(threads)
    for (int j0 = wL; j0 <= n - wR; ++j0) {
        if (found.load(std::memory_order_relaxed)) continue;
        std::vector<std::pair<int, uint8_t>> path(wR);
        auto dfsR = [&](auto&& self, int d, int st, const VecArr& acc) -> void {
            if (found.load(std::memory_order_relaxed)) return;
            if (d == wR) {
                uint64_t nk = pack_neg_base9(acc, mh);
                if (HT.get_min(nk) < j0) {
                    #pragma omp critical
                    {
                        if (!found.load()) {
                            found.store(true);
                            right_hit = path;
                            target_key = nk;
                            hit_j0 = j0;
                        }
                    }
                }
                return;
            }
            int lim = n - (wR - d);
            for (int p = st; p <= lim; ++p) {
                for (int s = 1; s <= 8; ++s) {
                    path[d] = {p, (uint8_t)s};
                    self(self, d + 1, p + 1, add_arr(acc, C[s][p], mh));
                }
            }
        };
        for (int s0 = 1; s0 <= 8; ++s0) {
            path[0] = {j0, (uint8_t)s0};
            dfsR(dfsR, 1, j0 + 1, C[s0][j0]);
        }
    }
    if (!found.load()) return false;

    std::vector<std::pair<int, uint8_t>> left_hit(wL);
    bool gotL = false;
    auto recL = [&](auto&& self, int d, int st, const VecArr& acc) -> void {
        if (gotL) return;
        if (d == wL) { if (pack_base9(acc, mh) == target_key) gotL = true; return; }
        int lim = hit_j0 - (wL - d);
        for (int p = st; p <= lim; ++p) {
            if (d == 0) { left_hit[0] = {p, 1}; self(self, 1, p + 1, C[1][p]); }
            else for (int s = 1; s <= 8; ++s) {
                left_hit[d] = {p, (uint8_t)s};
                self(self, d + 1, p + 1, add_arr(acc, C[s][p], mh));
                if (gotL) return;
            }
            if (gotL) return;
        }
    };
    recL(recL, 0, 0, z0);
    wit = left_hit;
    for (auto& kv : right_hit) wit.push_back(kv);
    return true;
}

struct Target { const char* id; const char* path; int n; int mh; int d_expected; };

int main(int argc, char** argv) {
    init_gf9();
    int threads = (argc >= 2) ? std::atoi(argv[1]) : 8;
    auto t0 = std::chrono::steady_clock::now();

    const Target targets[] = {
        {"hso_gf9_25_10_dperp8", "codes/hso_gf9_25_10_dperp8.txt", 25, 10, 8},
        {"hso_gf9_31_11_dperp8", "codes/hso_gf9_31_11_dperp8.txt", 31, 11, 8},
        {"hso_gf9_42_10_dperp7", "codes/hso_gf9_42_10_dperp7.txt", 42, 10, 7},
    };

    for (const auto& t : targets) {
        auto G = load_txt(t.path);
        if ((int)G.size() != t.mh || (int)G[0].size() != t.n) {
            std::fprintf(stderr, "[FAIL] %s bad dimensions\n", t.id); return 1;
        }
        if (!check_gram(G) || gf9_rank(G) != t.mh) {
            std::fprintf(stderr, "[FAIL] %s HSO/rank check failed\n", t.id); return 1;
        }
        VecArr C[9][64];
        for (int c = 0; c < t.n; ++c)
            for (int s = 1; s <= 8; ++s)
                for (int r = 0; r < t.mh; ++r) C[s][c].v[r] = MUL9[G[r][c]][s];

        std::vector<std::pair<int, uint8_t>> wit;
        int d_found = -1;
        for (int w = 1; w <= t.d_expected; ++w) {
            if (find_weight_w(C, t.mh, t.n, w, threads, wit)) {
                d_found = w;
                break;
            }
        }
        if (d_found != t.d_expected) {
            std::fprintf(stderr, "[FAIL] %s expected d=%d got %d\n", t.id, t.d_expected, d_found);
            return 1;
        }
        std::vector<uint8_t> vstar(t.n, 0);
        for (auto [idx, val] : wit) vstar[idx] = CONJ9[val];
        auto Gaug = G; Gaug.push_back(vstar);
        if (gf9_rank(Gaug) != t.mh + 1) {
            std::fprintf(stderr, "[FAIL] %s witness lies in C\n", t.id); return 1;
        }
        std::printf("[OK] %s: HSO [%d,%d]_9 -> pure [[%d,%d,%d]]_3 (exact zero-symmetry MITM: no wt<%d; witness in C^perp_H\\C wt=%d)\n",
                    t.id, t.n, t.mh, t.n, t.n - 2 * t.mh, d_found, d_found, d_found);
    }

    // Negative control: truncate hso_gf9_42_10_dperp7 to 6 rows -> must find dual weight <= 6
    auto G_trunc = load_txt("codes/hso_gf9_42_10_dperp7.txt");
    G_trunc.resize(6);
    VecArr C_tr[9][64];
    for (int c = 0; c < 42; ++c)
        for (int s = 1; s <= 8; ++s)
            for (int r = 0; r < 6; ++r) C_tr[s][c].v[r] = MUL9[G_trunc[r][c]][s];
    std::vector<std::pair<int, uint8_t>> wit_tr;
    bool found_low = false;
    for (int w = 1; w <= 6; ++w) {
        if (find_weight_w(C_tr, 6, 42, w, threads, wit_tr)) { found_low = true; break; }
    }
    if (!found_low) { std::fprintf(stderr, "[FAIL] negative control missed low-weight codeword!\n"); return 1; }
    std::printf("[OK] Negative control: truncated [42,6]_9 dual codeword of weight %zu detected.\n", wit_tr.size());

    double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    std::printf("[VERIFY PASS] All 3 codes certified in %.3fs.\n", dt);
    return 0;
}
