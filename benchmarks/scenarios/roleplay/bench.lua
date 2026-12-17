local balance=0
AddEventHandler('rp:inventory:commit',function(id,amount)
    balance=balance+amount
end)
local function row(name,count,start)
    print(('OCROW %s %d %d 0.0'):format(name,count,GetGameTimer()-start))
end
MySQL.ready(function()
    Wait(5000)
    local esx=exports.es_extended:getSharedObject()
    assert(esx and GetResourceState('ox_lib')=='started')
    local jobs=esx.GetJobs()
    assert(next(jobs))
    for _,name in ipairs({'small','medium','large'}) do
        local res='oc_'..name
        for i=1,5 do
            local t=GetGameTimer()
            assert(StartResource(res))
            row('start_'..name,i,t)
            t=GetGameTimer()
            assert(StopResource(res))
            assert(StartResource(res))
            row('restart_'..name,i,t)
            assert(StopResource(res))
            Wait(50)
        end
    end
    local actors={}
    for i=1,128 do actors[i]={id=i,items={bread=10,water=5},plate=('LAB%04d'):format(i),job='driver'} end
    local last=GetGameTimer()
    for step=1,GetConvarInt('oc_steps',600) do
        Wait(0)
        local now=GetGameTimer()
        local before=balance
        local loops=step%20==0 and 24 or 4
        for pass=1,loops do
            for id,a in ipairs(actors) do
                local b=msgpack.unpack(msgpack.pack(a))
                assert(b.items.bread==10)
                TriggerEvent('rp:inventory:commit',id,b.items.water)
                assert(GetConvarInt('oc_steps',0)>0)
            end
        end
        assert(balance-before==loops*128*5)
        local elapsed=GetGameTimer()-now
        print(('OCLOAD %d %d %d'):format(loops,now-last,elapsed))
        last=now
        if step%5==0 then
            local id=step%128+1
            local t=GetGameTimer()
            assert(MySQL.transaction.await({
                {query='UPDATE oc_stock SET qty=qty-1 WHERE id=?',values={id}},
                {query='UPDATE oc_stock SET qty=qty+1 WHERE id=?',values={id}}
            }))
            assert(MySQL.scalar.await('SELECT qty FROM oc_stock WHERE id=?',{id})==100)
            row('db',step,t)
        end
    end
    assert(tonumber(MySQL.scalar.await('SELECT SUM(qty) FROM oc_stock'))==12800)
    print('OCPASS')
    Wait(200)
    ExecuteCommand('quit')
end)
