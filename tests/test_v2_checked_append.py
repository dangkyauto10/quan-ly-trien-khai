import unittest
from v2_checked_append import checked_append, SCHEMAS, AppendUnconfirmed

class Fake:
    def __init__(self,header=None,address="NHAP_KHO!A2:J2",wrong=False):
        self.header=header if header is not None else SCHEMAS["NHAP_KHO"]
        self.address=address;self.wrong=wrong;self.calls=[]
    def row_values(self,n):return self.header
    def append_rows(self,rows,**kwargs):
        self.calls.append(kwargs);self.payload=rows
        return {"updates":{"updatedRange":self.address,"updatedRows":len(rows)}}
    def get(self,address,**kwargs):return [["wrong"]] if self.wrong else self.payload

class CheckedAppendTest(unittest.TestCase):
    row=["NK-1","DA880","date","RJ","Jack","Chiếc",400,"","ADMIN",""]
    def test_exact_range(self):
        f=Fake();self.assertEqual(checked_append(f,"NHAP_KHO",[self.row]),"A2:J2")
        self.assertEqual(f.calls[0]["table_range"],"A1:J")
        self.assertEqual(f.calls[0]["value_input_option"],"RAW")
    def test_shifted_write_unconfirmed(self):
        f=Fake(address="NHAP_KHO!M2:V2")
        with self.assertRaises(AppendUnconfirmed):checked_append(f,"NHAP_KHO",[self.row])
        self.assertEqual(len(f.calls),1)
    def test_readback_mismatch(self):
        f=Fake(wrong=True)
        with self.assertRaises(AppendUnconfirmed):checked_append(f,"NHAP_KHO",[self.row])
        self.assertEqual(len(f.calls),1)
    def test_bad_header_no_write(self):
        f=Fake(header=["wrong"])
        with self.assertRaises(ValueError):checked_append(f,"NHAP_KHO",[self.row])
        self.assertEqual(f.calls,[])
    def test_bad_row_no_write(self):
        f=Fake()
        with self.assertRaises(ValueError):checked_append(f,"NHAP_KHO",[self.row[:-1]])
        self.assertEqual(f.calls,[])
    def test_registration_blank_tail(self):
        f=Fake(SCHEMAS["DANG_KY_THANH_VIEN"],"DANG_KY_THANH_VIEN!A2:O2")
        checked_append(f,"DANG_KY_THANH_VIEN",[["DK-1"]+[""]*12])
        self.assertEqual(len(f.payload[0]),15)
