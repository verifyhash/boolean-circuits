// Standalone Magma verification script for the 29 record binary GF(2) linear codes.
// Run from the repository root: magma verify_magma.m
F := GF(2);
specs := [
  <"codes/gf2_203_21_d79.txt", 203, 21, 79, 108>,
  <"codes/gf2_204_21_d80.txt", 204, 21, 80, 478>,
  <"codes/gf2_214_21_d85.txt", 214, 21, 85, 135>,
  <"codes/gf2_215_21_d86.txt", 215, 21, 86, 613>,
  <"codes/gf2_221_21_d89.txt", 221, 21, 89, 129>,
  <"codes/gf2_222_21_d90.txt", 222, 21, 90, 764>,
  <"codes/gf2_224_21_d91.txt", 224, 21, 91, 203>,
  <"codes/gf2_225_21_d92.txt", 225, 21, 92, 1189>,
  <"codes/gf2_230_21_d95.txt", 230, 21, 95, 364>,
  <"codes/gf2_231_21_d96.txt", 231, 21, 96, 2835>,
  <"codes/gf2_209_20_d83.txt", 209, 20, 83, 102>,
  <"codes/gf2_210_20_d84.txt", 210, 20, 84, 431>,
  <"codes/gf2_213_20_d85.txt", 213, 20, 85, 80>,
  <"codes/gf2_214_20_d86.txt", 214, 20, 86, 360>,
  <"codes/gf2_216_20_d87.txt", 216, 20, 87, 122>,
  <"codes/gf2_217_20_d88.txt", 217, 20, 88, 581>,
  <"codes/gf2_220_20_d89.txt", 220, 20, 89, 80>,
  <"codes/gf2_221_20_d90.txt", 221, 20, 90, 467>,
  <"codes/gf2_223_20_d91.txt", 223, 20, 91, 110>,
  <"codes/gf2_224_20_d92.txt", 224, 20, 92, 690>,
  <"codes/gf2_229_20_d95.txt", 229, 20, 95, 196>,
  <"codes/gf2_230_20_d96.txt", 230, 20, 96, 1647>,
  <"codes/gf2_211_19_d85.txt", 211, 19, 85, 86>,
  <"codes/gf2_212_19_d86.txt", 212, 19, 86, 419>,
  <"codes/gf2_213_19_d86.txt", 213, 19, 86, 212>,
  <"codes/gf2_215_19_d87.txt", 215, 19, 87, 68>,
  <"codes/gf2_216_19_d88.txt", 216, 19, 88, 347>,
  <"codes/gf2_218_19_d89.txt", 218, 19, 89, 121>,
  <"codes/gf2_219_19_d90.txt", 219, 19, 90, 559>
];
for s in specs do
  fname := s[1]; n := s[2]; k := s[3]; dexp := s[4]; Aexp := s[5];
  lines := Split(Read(fname), "\n");
  rows := [ [ StringToInteger(ln[j]) : j in [1..n] ] : ln in lines | #ln eq n ];
  assert #rows eq k;
  G := Matrix(F, k, n, &cat rows);
  C := LinearCode(G);
  assert Length(C) eq n;
  assert Dimension(C) eq k;
  d := MinimumWeight(C);
  assert d eq dexp;
  Ad := NumberOfWords(C, d);
  assert Ad eq Aexp;
  printf "[PASS] [%o, %o, %o]_2 (A_%o = %o)\n", n, k, d, d, Ad;
end for;
print "ALL 29 RECORD BINARY GF(2) LINEAR CODES VERIFIED IN MAGMA.";
quit;
