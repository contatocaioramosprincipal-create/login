import numpy as np,cv2,unittest
from shutter import exposure
class Tests(unittest.TestCase):
 def test_static(self):
  a=np.random.default_rng(4).integers(0,256,(48,64,3),dtype=np.uint8)
  self.assertTrue(np.array_equal(a,exposure(lambda t:a,10,30,180,8)))
 def test_motion(self):
  def f(t):
   a=np.zeros((64,128,3),np.uint8);a[:10]=[10,100,35];x=round(10+8*t);a[20:45,x:x+15]=255;return a
  a=f(8);b=exposure(f,8,30,180,8)
  self.assertFalse(np.array_equal(a,b));self.assertTrue(np.array_equal(a[:10],b[:10]));self.assertGreater(np.count_nonzero((b[20:45]>0)&(b[20:45]<255)),0)
 def test_zero(self):
  a=np.full((4,4,3),127,np.uint8);self.assertTrue(np.array_equal(a,exposure(lambda t:a,0,1,0,16)))
if __name__=='__main__':unittest.main(verbosity=2)
