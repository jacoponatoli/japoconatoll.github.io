#!/bin/bash
curl -s https://locusonus.org/soundmap/list/ > /tmp/l.json
python3 - <<'P'
import json,subprocess
l=json.load(open('/tmp/l.json'));print('streams',len(l))
for x in l[:40]:
    u=x['url'];h=subprocess.run(['curl','-s','-m','6','-o','/dev/null','-D','-','-H','Origin: https://jacoponatoli.net','-r','0-2000',u],capture_output=True,text=True).stdout
    st=[ln for ln in h.splitlines() if ln.startswith('HTTP') or ln.lower().startswith(('access-control-allow-origin','content-type','icy-'))]
    print(x['id'],x['name'][:40],x['ext'],u,'|',' ; '.join(st[:4]))
P
n=rpi_orcasound_lab; ts=$(curl -s https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/latest.txt | tr -d '\n\r ')
seg=$(curl -s https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/hls/$ts/live.m3u8 | grep -v '^#' | tail -1)
curl -s -o /tmp/s.ts "https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/hls/$ts/$seg"
python3 - <<'P'
d=open('/tmp/s.ts','rb').read();print('ts bytes',len(d))
# find PMT stream types
for i in range(0,min(len(d),188*20),188):
    p=d[i:i+188];pid=((p[1]&0x1f)<<8)|p[2]
    if pid==0x1000 or pid==4096:
        print('pmt',p[:40].hex())
# find ADTS sync in PES payload
k=d.find(b'\xff\xf1');print('adts fff1 at',k,d[k:k+7].hex() if k>=0 else '')
k=d.find(b'\xff\xf9');print('adts fff9 at',k)
P
curl -s -o /tmp/m.mseed "https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=ANMO&loc=00&cha=BHZ&starttime=$(date -u -d '-90 min' +%Y-%m-%dT%H:%M:%S)&endtime=$(date -u -d '-30 min' +%Y-%m-%dT%H:%M:%S)"
python3 - <<'P'
import struct
d=open('/tmp/m.mseed','rb').read();print('mseed bytes',len(d))
print(d[:64])
fo=struct.unpack('>H',d[46:48])[0];bo=struct.unpack('>H',d[44:46])[0];print('first blockette',fo,'data offset',bo,'nsamp',struct.unpack('>H',d[30:32])[0],'rate fac/mul',struct.unpack('>hh',d[32:36]))
print('b1000',d[fo:fo+8].hex())
P
for c in HHZ LHZ; do curl -s -o /tmp/x "https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=ANMO&loc=00&cha=$c&starttime=$(date -u -d '-90 min' +%Y-%m-%dT%H:%M:%S)&endtime=$(date -u -d '-30 min' +%Y-%m-%dT%H:%M:%S)"; echo "$c $(stat -c%s /tmp/x)"; done
for s in IU.COLA IU.KONO IU.MAJO IU.TATO IU.PAB IU.SNZO IU.HRV IU.CTAO IU.KIP IU.TSUM IU.LSZ IU.SFJD IU.PMSA IU.QSPA IU.RCBR IU.GNI IU.KEV IU.MACI IU.TRQA IU.YAK II.BFO II.KDAK GE.WLF G.SSB; do n=${s%.*};t=${s#*.}; curl -s -o /tmp/x "https://service.earthscope.org/fdsnws/dataselect/1/query?net=$n&sta=$t&cha=BHZ&starttime=$(date -u -d '-90 min' +%Y-%m-%dT%H:%M:%S)&endtime=$(date -u -d '-80 min' +%Y-%m-%dT%H:%M:%S)"; echo "$s $(stat -c%s /tmp/x)"; done
