import unittest
from v2_revoke_allocation import revoke_plan,TABLES

class RevokeTests(unittest.TestCase):
    def snapshot(self):
        s={k:[] for k in (*TABLES,"BAO_CAO_TRIEN_KHAI","BAN_GIAO_TAP_KET")}
        for i in range(136):
            p="P"+str(i)
            for j,(sku,q) in enumerate([("SW",1),("LAN",305),("RJ",16)]):
                row=2+i*3+j; aid="PB-"+str(row)
                base={"Mã dự án":"DA880","Mã điểm":p,"SKU":sku,"_row":row}
                s["KHO_PHAN_BO"].append(dict(base,**{"Mã phân bổ":aid,"Mã đợt":"PB","SL phân bổ":q,"Trạng thái":"Đã phân bổ"}))
                s["DM_CHUAN"].append(dict(base,**{"Mã đợt phân bổ":"PB","SL \nphân bổ":q,"Trạng thái":"Đã phân bổ"}))
                s["VAN_CHUYEN"].append(dict(base,**{"Mã phân bổ":aid,"Mã nhiệm vụ VC":"VC-"+aid,"SL giao":q,"Trạng thái":"Chưa giao","SL thực tế":"","Tên xã/phường/đơn vị":"Xã thử"}))
                s["LAP_DAT"].append(dict(base,**{"Mã phân bổ":aid,"Mã nhiệm vụ LD":"LD-"+aid,"SL lắp":q,"Trạng thái":"Chưa lắp","SL thực tế":"","Tên xã/phường/đơn vị":"Xã thử"}))
            s["TIEN_DO"].append({"Mã dự án":"DA880","Mã điểm":p,"Tên điểm":"Xã thử","_row":i+2})
        return s
    def test_revoke_136_sites(self):
        s=self.snapshot();ids={k:i for i,k in enumerate(TABLES)}
        req,n,p=revoke_plan("DA880","PB",s,ids,"admin","2026-11-30")
        self.assertEqual((n,p),(408,136))
        self.assertEqual(len(req),6)
        self.assertEqual(req[0]["deleteDimension"]["range"]["startIndex"],1)
        self.assertEqual(req[0]["deleteDimension"]["range"]["endIndex"],409)
        self.assertEqual(len(s["KHO_PHAN_BO"]),408)
        self.assertIn("appendCells",req[-1])
    def test_refuse_started(self):
        s=self.snapshot();s["VAN_CHUYEN"][0]["Trạng thái"]="Đã giao hàng"
        with self.assertRaises(ValueError):revoke_plan("DA880","PB",s,{k:i for i,k in enumerate(TABLES)},"admin","date")
    def test_refuse_mismatch(self):
        s=self.snapshot();s["LAP_DAT"][0]["SL lắp"]=2
        with self.assertRaises(ValueError):revoke_plan("DA880","PB",s,{k:i for i,k in enumerate(TABLES)},"admin","date")
    def test_refuse_handover(self):
        s=self.snapshot();s["BAN_GIAO_TAP_KET"].append({"Mã dự án":"DA880","Mã điểm":"P0"})
        with self.assertRaises(ValueError):revoke_plan("DA880","PB",s,{k:i for i,k in enumerate(TABLES)},"admin","date")
