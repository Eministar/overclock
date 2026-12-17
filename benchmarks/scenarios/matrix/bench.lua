local balance=0
local function receive(n,obj)
    assert(obj.key==n)
    balance=balance+n
end
local short,long='oc:tick','oc:inventory:server:updateItem'
AddEventHandler(short,receive)
AddEventHandler(long,receive)
local obj={key=1}
local function measure(name,n,fn)
    Wait(0)
    local mem=collectgarbage('count')
    local start=GetGameTimer()
    for i=1,n do fn(i) end
    local dt=GetGameTimer()-start
    print(('OCROW %s %d %d %.2f'):format(name,n,dt,collectgarbage('count')-mem))
end
CreateThread(function()
    Wait(1500)
    local big={items={},name='inventory'}
    for i=1,64 do big.items[i]={id=i,qty=i%8,label='tool'} end
    local mp,js=msgpack.pack(big),json.encode(big)
    for round=1,GetConvarInt('oc_rounds',12) do
        local before=balance
        measure('dispatch',10000,function() TriggerEvent(short,1,obj) end)
        measure('long',10000,function() TriggerEvent(long,1,obj) end)
        measure('alternating',5000,function(i) TriggerEvent(i%2==0 and short or long,1,obj) end)
        assert(balance-before==25000)
        measure('native',150000,function() assert(GetConvarInt('oc_missing',7)==7) end)
        measure('string',60000,function() assert(GetConvar('oc_missing','test')=='test') end)
        measure('timer',150000,function() assert(type(GetGameTimer())=='number') end)
        measure('lua',300000,function(i) local a={i,i+2} assert(a[2]-a[1]==2) end)
        measure('pure',400000,function(i) assert((i*3-i)==i*2) end)
        measure('small',25000,function() assert(msgpack.unpack(msgpack.pack(obj)).key==1) end)
        measure('mpEncode',1500,function() assert(#msgpack.pack(big)==#mp) end)
        measure('mpDecode',1000,function() assert(msgpack.unpack(mp).items[64].id==64) end)
        measure('jsEncode',750,function() assert(#json.encode(big)==#js) end)
        measure('jsDecode',750,function() assert(json.decode(js).items[64].id==64) end)
        measure('mixed',4000,function(i)
            local id=GetConvarInt('oc_missing',i)
            local item=msgpack.unpack(msgpack.pack({key=id}))
            TriggerEvent(long,id,item)
            if i%10==0 then assert(json.decode(json.encode(item)).key==i) end
        end)
        assert(balance-before==25000+8002000)
    end
    print('OCPASS')
    Wait(200)
    ExecuteCommand('quit')
end)
