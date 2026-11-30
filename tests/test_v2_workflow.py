import unittest
from decimal import Decimal
import v2_workflow as w

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        s=w.project(w.initial(),"TEST")
        s=w.add_sites(s,[(f"P{i}",f"Xã thử {i}",6 if i<=121 else 12) for i in range(1,136)]+[("BTC","Ban Tổ chức",8)])
        for sku,name,unit,stage,integer,kind in [
            ("SW","Switch","Chiếc","GD1",True,"SWITCH"),
            ("LAN","Cáp mạng","Mét","GD1",False,"CABLE"),
            ("RJ","RJ45","Chiếc","GD1",True,"RJ45"),
            ("PC","Máy tính","Bộ","GD2",True,"PC")]:
            s=w.catalog(s,sku,name,unit,stage,integer,kind)
        for sku,amount in [("SW",136),("LAN",41480),("RJ",2200),("PC",900)]:s=w.receive(s,sku,amount,"NK-"+sku)
        self.group=[f"P{i}" for i in range(1,122)]
        for sku,n in [("SW",1),("LAN",305),("RJ",16),("PC",6)]:s=w.set_quota(s,sku,{p:n for p in self.group})
        for sku,n in [("SW",1),("LAN",305),("RJ",20),("PC",8)]:s=w.set_quota(s,sku,{"BTC":n})
        self.s=s
    def test_initial_empty(self):
        self.assertEqual(w.initial()["project"],"")
        self.assertFalse(w.initial()["receipts"])
    def test_real_group_and_exception(self):
        s=self.s;rows=w.preview(s,self.group,["SW","LAN","RJ"])
        self.assertEqual(len(rows),363)
        self.assertEqual(sum(q for _,k,q in rows if k=="RJ"),1936)
        s=w.allocate(s,self.group,["SW","LAN","RJ"],121,rows,"PB1")
        r=w.preview(s,["BTC"],["SW","LAN","RJ"])
        s=w.allocate(s,["BTC"],["SW","LAN","RJ"],1,r,"PB2")
        self.assertEqual(len({p for p,k in s["allocations"]}),122)
        self.assertEqual(s["allocations"]["BTC","RJ"]["qty"],20)
        self.assertEqual(w.inventory(s)["SW"]["remaining"],14)
        self.assertEqual(w.inventory(s)["RJ"]["remaining"],244)
    def test_no_accidental_all_136(self):
        s=self.s
        with self.assertRaises(ValueError):w.preview(s,list(s["sites"]),["SW","LAN","RJ"])
        r=w.preview(s,self.group,["SW","LAN","RJ"])
        with self.assertRaises(ValueError):w.allocate(s,self.group,["SW","LAN","RJ"],136,r,"PB1")
        self.assertFalse(s["allocations"])
    def test_wrong_preview_does_not_write(self):
        s=self.s
        with self.assertRaises(ValueError):w.allocate(s,["P1"],["SW"],1,[("P2","SW",Decimal(1))],"PB")
        self.assertFalse(s["allocations"])
    def test_receive_again_same_sku(self):
        s=w.receive(self.s,"RJ",100,"new")
        self.assertEqual(w.inventory(s)["RJ"]["received"],2300)
        with self.assertRaises(ValueError):w.receive(s,"RJ",100,"new")
        with self.assertRaises(ValueError):w.receive(s,"RJ",0.5,"new2")
    def test_comma_duplicate_blocked(self):
        with self.assertRaises(ValueError):w.add_sites(self.s,[("NEW","Ban, Tổ chức",8)])
    def test_stock_shortage(self):
        s=w.set_quota(self.s,"RJ",{"P1":2201})
        with self.assertRaises(ValueError):w.preview(s,["P1"],["RJ"])
    def test_adjust_and_withdraw(self):
        s=self.s;rows=w.preview(s,["P1"],["RJ"])
        s=w.allocate(s,["P1"],["RJ"],1,rows,"PB")
        s=w.adjust(s,"P1","RJ",16,20)
        self.assertEqual(s["sites"]["P1"]["quota"]["RJ"],20)
        s=w.withdraw(s,"PB")
        self.assertFalse(s["allocations"])
        self.assertEqual(w.inventory(s)["RJ"]["remaining"],2200)
        self.assertEqual(s["sites"]["P1"]["quota"]["RJ"],20)
    def ready(self):
        s=self.s
        for role,team in [("VC","V"),("GD1","N"),("GD2","C")]:
            s=w.add_team(s,team,team,role);s=w.assign_team(s,"P1",role,team)
        skus=["SW","LAN","RJ","PC"]
        s=w.allocate(s,["P1"],skus,1,w.preview(s,["P1"],skus),"PB")
        return s
    def test_evidence_and_wrong_team(self):
        s=self.ready()
        with self.assertRaises(ValueError):w.report(s,"P1","VC","N","SW",1,"r",1)
        with self.assertRaises(ValueError):w.report(s,"P1","VC","V","SW",1,"r",0)
        with self.assertRaises(ValueError):w.report(s,"P1","VC","V","SW",1,"r",6)
        with self.assertRaises(ValueError):w.report(s,"P1","GD1","N","SW",1,"r",1)
    def test_hub_cannot_double_count(self):
        s=self.ready()
        with self.assertRaises(ValueError):w.report(s,"P1","VC","V","SW",1,"r",1,None,"HUB","BB","C")
        s=w.report(s,"P1","VC","V","SW",1,"r",1,None,"HUB","BB","N")
        self.assertEqual(s["allocations"]["P1","SW"]["hub"],1)
        with self.assertRaises(ValueError):w.report(s,"P1","VC","V","SW",1,"r2",1)
        with self.assertRaises(ValueError):w.withdraw(s,"PB")
        with self.assertRaises(ValueError):w.adjust(s,"P1","SW",1,2)
    def test_stage_sequence(self):
        s=self.ready()
        for sku,n in [("SW",1),("LAN",305),("RJ",16),("PC",6)]:s=w.report(s,"P1","VC","V",sku,n,"V-"+sku,1)
        with self.assertRaises(ValueError):w.report(s,"P1","GD2","C","PC",6,"C-PC",1,(22,105))
        for sku,n in [("SW",1),("LAN",305),("RJ",16)]:s=w.report(s,"P1","GD1","N",sku,n,"N-"+sku,1,(22,105))
        with self.assertRaises(ValueError):w.handover(s,"P1","GD1","N",True,"BB1",5,True)
        with self.assertRaises(ValueError):w.handover(s,"P1","GD1","N",True,"BB1",6,False)
        s=w.handover(s,"P1","GD1","N",True,"BB1",6,True)
        self.assertTrue(w.done(s,"P1","GD1"));self.assertFalse(w.done(s,"P1","GD2"))
        s=w.report(s,"P1","GD2","C","PC",6,"C-PC",1,(22,105))
        s=w.handover(s,"P1","GD2","C",True,"BB2",6)
        self.assertTrue(w.done(s,"P1","GD2"))
    def test_required_pc_plan(self):
        s=self.ready()
        with self.assertRaises(ValueError):w.handover(s,"P1","GD1","N",True,"BB1",6,True)

if __name__=="__main__":unittest.main()
