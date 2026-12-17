local count = 0
local function receive(n, obj)
    assert(obj.key == n)
    count = count + n
end
AddEventHandler('oc:tick', receive)
AddEventHandler('oc:second', receive)
CreateThread(function()
    Wait(500)
    local ref = AddEventHandler('oc:gone', function() error('removed') end)
    RemoveEventHandler(ref)
    TriggerEvent('oc:gone')
    TriggerEvent('oc:second', 3, {key=3})
    assert(count == 3)
    local done = false
    AddEventHandler('oc:nested', function()
        TriggerEvent('oc:tick', 1, {key=1})
        Wait(0)
        done = true
    end)
    TriggerEvent('oc:nested')
    Wait(100)
    assert(done and count == 4)
    local obj = {key=1}
    local function measure(name, reps, fn)
        Wait(100)
        local before = collectgarbage('count')
        local t = GetGameTimer()
        for i=1,reps do fn(i) end
        local dt = GetGameTimer()-t
        print(('OCROW %s %d %d %.2f'):format(name,reps,dt,collectgarbage('count')-before))
    end
    for run=0,7 do
        local start = count
        measure('dispatch',10000,function() TriggerEvent('oc:tick',1,obj) end)
        assert(count-start == 10000)
        measure('native',150000,function() assert(GetConvarInt('oc_missing',7)==7) end)
        measure('codec',20000,function() assert(msgpack.unpack(msgpack.pack(obj)).key==1) end)
        measure('lua',300000,function(i) local a={i,i+2} assert(a[2]-a[1]==2) end)
    end
    local long = 'oc:inventory:server:updateItem'
    AddEventHandler(long, receive)
    for _,units in ipairs({0,32,64,128,256}) do
        local last = GetGameTimer()
        for i=1,41 do
            Wait(0)
            local now = GetGameTimer()
            local start = count
            for j=1,units*32 do TriggerEvent(long,1,obj) end
            local elapsed = GetGameTimer()-now
            assert(count-start == units*32)
            if i>1 then print(('OCLOAD %d %d %d'):format(units,now-last,elapsed)) end
            last = now
        end
    end
    print('OCPASS')
    Wait(250)
    ExecuteCommand('quit')
end)
