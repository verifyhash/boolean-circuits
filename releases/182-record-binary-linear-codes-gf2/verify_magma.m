// Standalone Magma verification script for the 10 record binary GF(2) linear codes.
// Run from the repository root: magma verify_magma.m
F := GF(2);
specs := [
  <"codes/gf2_207_21_d81.txt", 207, 21, 81, 97>,
  <"codes/gf2_208_21_d82.txt", 208, 21, 82, 438>,
  <"codes/gf2_211_21_d83.txt", 211, 21, 83, 64>,
  <"codes/gf2_212_21_d84.txt", 212, 21, 84, 359>,
  <"codes/gf2_227_21_d93.txt", 227, 21, 93, 334>,
  <"codes/gf2_228_21_d94.txt", 228, 21, 94, 1926>,
  <"codes/gf2_206_20_d81.txt", 206, 20, 81, 60>,
  <"codes/gf2_207_20_d82.txt", 207, 20, 82, 273>,
  <"codes/gf2_226_20_d93.txt", 226, 20, 93, 211>,
  <"codes/gf2_227_20_d94.txt", 227, 20, 94, 1141>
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
print "ALL 10 RECORD BINARY GF(2) LINEAR CODES VERIFIED IN MAGMA.";
quit;
