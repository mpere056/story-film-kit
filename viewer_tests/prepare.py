"""Small helpers for pack.py: a file's fingerprint, a film's length and the windows it is shown in."""
import hashlib
import cv2


def digest(f):
 with open(f,'rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()


def probe(f,stop):
 if not f.is_file():raise FileNotFoundError(f)
 cap=cv2.VideoCapture(str(f));fps=cap.get(5);frames=int(cap.get(7));cap.release()
 if not fps or not frames or (stop and stop>frames):raise ValueError(f)
 return round((stop or frames)/fps,5)


def windows(t):
 a=[0.,4.,12.]
 while t-a[-1]>14:a.append(a[-1]+12)
 assert a[-1]<t
 return list(zip(a,a[1:]+[t]))
