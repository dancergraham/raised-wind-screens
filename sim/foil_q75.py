"""10 m foil as a body force with lift cut to 75% (finite-wing loss at aspect ratio 5). usage: foil_q75.py [ranks]"""
import sys
import finite as FI, finite_foil as FF, foilcase as F
if __name__ == "__main__":
    D, L = FF.T2D[(2., -15.)]; FF.T2D[(2., -15.)] = (D, .75*L); F.write_case = FF.patched(2., -15., 2.2, 5.)
    FI.case("foil_c2q75_s10", 2.2, 2.87, 10., ranks=int(sys.argv[1]) if len(sys.argv) > 1 else 3)
