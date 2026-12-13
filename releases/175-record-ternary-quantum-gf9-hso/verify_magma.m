// Independent Magma CAS verification of the three GF(9)-linear
// Hermitian self-orthogonal codes in codes/*.txt.
// Field isomorphism: GF(9) = F_3[i]/(i^2 + 1) embedded into Magma's GF(9)
// via i := w^2, where w is Magma's primitive element of GF(9) (so i^2 = -1).
F<w> := GF(9);
i := w^2;
assert i^2 + F!1 eq 0;
map_el := [F!0, F!1, F!2, i, F!1 + i, F!2 + i, F!2*i, F!1 + F!2*i, F!2 + F!2*i];

function LoadHSO(filename, m, n)
    lines := Split(Read(filename), "\n");
    rows := [];
    for line in lines do
        if #line eq 0 or line[1] eq "#" then continue; end if;
        toks := Split(line, " ");
        if #toks eq 0 then continue; end if;
        Append(~rows, [map_el[StringToInteger(t) + 1] : t in toks]);
    end for;
    return Matrix(F, rows);
end function;

function HermConj(G)
    return Matrix(F, [[G[r,c]^3 : c in [1..Ncols(G)]] : r in [1..Nrows(G)]]);
end function;

G := LoadHSO("codes/hso_gf9_25_10_dperp8.txt", 10, 25);
assert Nrows(G) eq 10 and Ncols(G) eq 25;
assert Rank(G) eq 10;
assert IsZero(G * Transpose(HermConj(G)));
C_dual := Dual(LinearCode(HermConj(G)));
d_dual := MinimumWeight(C_dual);
printf "[MAGMA] hso_gf9_25_10_dperp8: HSO [25,10]_9, d(C^{perp_H}) = %o (expected 8), pure [[25,5,%o]]_3\n", d_dual, d_dual;
assert d_dual eq 8;

G := LoadHSO("codes/hso_gf9_31_11_dperp8.txt", 11, 31);
assert Nrows(G) eq 11 and Ncols(G) eq 31;
assert Rank(G) eq 11;
assert IsZero(G * Transpose(HermConj(G)));
C_dual := Dual(LinearCode(HermConj(G)));
d_dual := MinimumWeight(C_dual);
printf "[MAGMA] hso_gf9_31_11_dperp8: HSO [31,11]_9, d(C^{perp_H}) = %o (expected 8), pure [[31,9,%o]]_3\n", d_dual, d_dual;
assert d_dual eq 8;

G := LoadHSO("codes/hso_gf9_42_10_dperp7.txt", 10, 42);
assert Nrows(G) eq 10 and Ncols(G) eq 42;
assert Rank(G) eq 10;
assert IsZero(G * Transpose(HermConj(G)));
C_dual := Dual(LinearCode(HermConj(G)));
d_dual := MinimumWeight(C_dual);
printf "[MAGMA] hso_gf9_42_10_dperp7: HSO [42,10]_9, d(C^{perp_H}) = %o (expected 7), pure [[42,22,%o]]_3\n", d_dual, d_dual;
assert d_dual eq 7;

print "[MAGMA PASS] All 3 GF(9) Hermitian self-orthogonal codes verified.";
quit;
