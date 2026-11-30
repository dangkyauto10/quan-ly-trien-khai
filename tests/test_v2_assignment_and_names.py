import unittest
from v2_phase_assignment import Team, SiteState, assign, submit, NETWORK, PC
from v2_phase_rules import SitePlan, NetworkReport, PCReport
from preview_allocation_groups import match_contract_locations
from preview_import_locations import normalize_name

class PhaseAssignmentTests(unittest.TestCase):
    def setUp(self):
        self.s = SiteState(SitePlan("TEST","A",6))
        self.n = Team("TEST","N",frozenset({NETWORK}))
        self.p = Team("TEST","P",frozenset({PC}))
        self.s = assign(self.s,NETWORK,self.n,0)
        self.s = assign(self.s,PC,self.p,1)

    def test_independent_ownership(self):
        self.assertEqual((self.s.network_team,self.s.pc_team),("N","P"))
        with self.assertRaises(ValueError):
            submit(self.s,NETWORK,self.p,NetworkReport(1,6,True,True),"r",2)
        with self.assertRaises(ValueError):
            submit(self.s,PC,self.p,PCReport(1,1,False),"r",2)

    def test_complete_sequence(self):
        s = submit(self.s,NETWORK,self.n,NetworkReport(1,3,True,False),"r1",2)
        s = submit(s,NETWORK,self.n,NetworkReport(1,6,True,True),"r2",3)
        s = submit(s,PC,self.p,PCReport(6,6,True),"r3",4)
        self.assertTrue(s.pc.handover_confirmed)
        self.assertEqual(s.revision,5)
        self.assertEqual(len(s.report_ids),3)
        with self.assertRaises(ValueError):
            submit(s,PC,self.p,PCReport(6,6,True),"r4",5)

    def test_stale_revision_duplicate_and_regression(self):
        s = submit(self.s,NETWORK,self.n,NetworkReport(1,3,True,False),"r",2)
        for report,rid,rev in [(NetworkReport(1,4,True,False),"r",3),
                               (NetworkReport(1,4,True,False),"new",2),
                               (NetworkReport(1,2,True,False),"new",3)]:
            with self.assertRaises(ValueError):
                submit(s,NETWORK,self.n,report,rid,rev)
        with self.assertRaises(ValueError):
            assign(s,NETWORK,Team("TEST","N2",frozenset({NETWORK})),3)

    def test_wrong_project_inactive_wrong_phase(self):
        for t in (Team("OTHER","N2",frozenset({NETWORK})),
                  Team("TEST","N2",frozenset({NETWORK}),False),
                  self.p):
            with self.assertRaises(ValueError):
                assign(self.s,NETWORK,t,2)

class CommaLocationTests(unittest.TestCase):
    def point(self,pid,name,project="TEST",status="Hoạt động"):
        return {"Mã dự án":project,"Mã điểm":pid,"Tên xã/phường/đơn vị":name,"Trạng thái":status}
    def test_comma_variant_unique(self):
        a=self.point("A","Báo phát thanh và truyền hình tỉnh")
        b=self.point("B","Báo, phát thanh và truyền hình tỉnh","OTHER")
        c=self.point("C","Báo, phát thanh và truyền hình tỉnh",status="Tạm ngừng")
        self.assertEqual(match_contract_locations("TEST",[a,b,c],["Báo, phát thanh và truyền hình tỉnh"]),(["A"],[]))
        self.assertEqual(normalize_name(a["Tên xã/phường/đơn vị"]),normalize_name(b["Tên xã/phường/đơn vị"]))
    def test_ambiguous_even_exact_name_and_duplicate(self):
        a=self.point("A","Báo phát thanh và truyền hình tỉnh")
        b=self.point("B","Báo, phát thanh và truyền hình tỉnh")
        self.assertTrue(match_contract_locations("TEST",[a,b],[a["Tên xã/phường/đơn vị"]])[1])
        self.assertEqual(match_contract_locations("TEST",[a,b],["A"]),(["A"],[]))
        self.assertTrue(match_contract_locations("TEST",[a],["A",b["Tên xã/phường/đơn vị"]])[1])
    def test_no_fuzzy_guesses(self):
        a=self.point("A","Xã 12")
        self.assertTrue(match_contract_locations("TEST",[a],["Xã 1"])[1])

if __name__=="__main__":
    unittest.main()
