import os, asyncio, time
from unittest.mock import patch
from aiohttp.test_utils import TestServer, TestClient
os.environ['DB_PATH']=':memory:'
os.environ.pop('AI_KEY',None)
import app as a

async def test():
    async with TestClient(TestServer(a.app)) as c:
        base='/api/matches/demo/'
        async def get(path): return await (await c.get(path)).json()
        headers={}
        async def post(path,data,status=200):
            r=await c.post(path if path.startswith('/') else base+path,json=data,headers=headers)
            assert r.status==status,(path,r.status,await r.text())
            return await r.json()
        assert await get('/api/health')=={'status':'ok'}
        assert (await c.get('/')).status==200
        user=dict(email='test@example.com',password='pass1234',name='Test',role='admin')
        assert (await post('/api/auth/signup',user))['user']['role']=='fan'
        await post('simulate',{},401)
        headers['Authorization']='Bearer '+(await post('/api/auth/login',user))['token']
        await post('simulate',{},403)
        await post('chat',dict(text='idiot'),422)
        for i in range(5): await post('chat',dict(text='hello'))
        await post('chat',dict(text='hello'),429)
        assert 'can’t' in (await post('ask',dict(question='Tomorrow weather?')))['answer']
        with patch('app.random.choices',return_value=['0']):
            while a.latest()['legal']<6:a.deliver()
            d=dict(innings=1,over=2,bucket='0-5')
            await post('predictions',d)
            await post('predictions',d,409)
            with patch('app.random.choices',return_value=['Wd']):
                b=a.deliver()
                assert b['legal']==6 and b['ballRuns']==1
            await post('predictions',d,409)
            for _ in range(6):a.deliver()
        assert (await get(base+'leaderboard'))['leaderboard'][0]['points']==10
        cursor=a.latest()['seq']
        url='/ws?matchId=demo&since='+str(cursor)
        sockets=await asyncio.gather(*(c.ws_connect(url) for _ in range(50)))
        for _ in range(3):
            events=await asyncio.wait_for(asyncio.gather(*(s.receive_json() for s in sockets)),4)
            cursor+=1
            assert all(e['seq']==cursor and e['type']=='ball' for e in events)
            delay=time.time()-events[0]['ts']
            print('50 clients, seq',cursor,'seconds',round(delay,4))
            assert delay<1
        await asyncio.gather(*(s.close() for s in sockets))
        s=await c.ws_connect(url)
        for x in (await get(base+'balls?since='+url.split('=')[-1]))['balls']:
            assert x==await s.receive_json()
        await s.close()
        for _ in range(300): a.deliver()
        assert a.latest()['innings']>=3
        print('All checks passed')

if __name__=='__main__': asyncio.run(test())
