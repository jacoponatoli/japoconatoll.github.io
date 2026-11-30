import json,asyncio,subprocess,sys
subprocess.run([sys.executable,'-m','pip','install','-q','websockets'])
import websockets
async def m():
    n=0;out=[]
    try:
        async with websockets.connect('wss://ris-live.ripe.net/v1/ws/?client=ambient-s') as ws:
            await ws.send(json.dumps({"type":"ris_subscribe","data":{"type":"UPDATE"}}))
            end=asyncio.get_event_loop().time()+5
            while asyncio.get_event_loop().time()<end:
                try: msg=await asyncio.wait_for(ws.recv(),2)
                except Exception: break
                n+=1
                if n<3: out.append(msg[:300])
    except Exception as e: out.append('error '+repr(e))
    print('RIS LIVE msgs in 5s:',n);print('\n'.join(out))
asyncio.run(m())
