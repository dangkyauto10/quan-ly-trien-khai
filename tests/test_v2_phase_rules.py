import unittest
from v2_phase_rules import SitePlan, NetworkReport, PCReport, phase_progress, summarize

class V2PhaseTests(unittest.TestCase):
    def test_all_expected_quantities(self):
        for q in (2, 3, 4, 5, 6, 12, 13, 15):
            with self.subTest(pcs=q):
                p = SitePlan("880", f"TEST-{q}", q)
                self.assertFalse(phase_progress(p)["site_done"])
                n = NetworkReport(1, q, True, True)
                r = phase_progress(p, n)
                self.assertTrue(r["network_done"])
                self.assertFalse(r["site_done"])
                self.assertEqual(r["pc_status"], "Chờ lắp PC")
                r = phase_progress(p, n, PCReport(q,q,True))
                self.assertTrue(r["site_done"])
    def test_network_partial_cannot_accept(self):
        with self.assertRaises(ValueError):
            phase_progress(SitePlan("880","A",6), NetworkReport(1,5,True,True))
    def test_network_missing_uplink_cannot_accept(self):
        with self.assertRaises(ValueError):
            phase_progress(SitePlan("880","A",6), NetworkReport(1,6,False,True))
    def test_pc_before_network_acceptance(self):
        with self.assertRaises(ValueError):
            phase_progress(SitePlan("880","A",6), NetworkReport(1,6,True,False), PCReport(1,1,False))
    def test_pc_partial_cannot_accept(self):
        with self.assertRaises(ValueError):
            phase_progress(SitePlan("880","A",6), NetworkReport(1,6,True,True), PCReport(6,5,True))
    def test_pc_actual_cannot_exceed_plan(self):
        with self.assertRaises(ValueError):
            phase_progress(SitePlan("880","A",6), NetworkReport(1,6,True,True), PCReport(7,7,False))
    def test_pc_lan_cannot_exceed_installed(self):
        with self.assertRaises(ValueError):
            phase_progress(SitePlan("880","A",6), NetworkReport(1,6,True,True), PCReport(3,4,False))
    def test_port_capacity(self):
        with self.assertRaises(ValueError):
            SitePlan("880","A",24)
    def test_duplicate_site_rejected(self):
        a = (SitePlan("880","A",6), NetworkReport(), PCReport())
        with self.assertRaises(ValueError):
            summarize([a,a])
    def test_dashboard_counts(self):
        a = (SitePlan("880","A",6), NetworkReport(1,6,True,True), PCReport())
        b = (SitePlan("880","B",2), NetworkReport(1,2,True,True), PCReport(2,2,True))
        c = (SitePlan("880","C",15), NetworkReport(), PCReport())
        r = summarize([a,b,c])
        self.assertEqual((r["sites"],r["network_done"],r["pc_done"],r["site_done"],r["waiting_pc"]),(3,2,1,1,1))
        self.assertEqual((r["planned_pcs"],r["tested_outlets"],r["installed_pcs"]),(23,8,2))

if __name__ == "__main__":
    unittest.main()
