CreateThread(function()
    Wait(1500)
    local cases={{'0',0},{'00000123',123},{'999999999',999999999},{'-7',-7},{'+42',42},{' 123',123},{'tRuE',1},{'FALSE',0},{'123xyz',123},{'bad',-77},{'99999999999',-77},{'2147483647',2147483647}}
    for i,c in ipairs(cases) do
        assert(GetConvarInt('oc_case'..i,-77)==c[2],'case '..i)
    end
    local function measure(name,fn)
        Wait(0)
        local before=collectgarbage('count')
        local t=GetGameTimer()
        for i=1,130000 do fn(i) end
        local dt=GetGameTimer()-t
        print(('OCROW %s %d %d %.2f'):format(name,130000,dt,collectgarbage('count')-before))
    end
    for r=1,GetConvarInt('oc_rounds',16) do
        measure('numeric',function() assert(GetConvarInt('oc_case2',-77)==123) end)
        measure('single',function() assert(GetConvarInt('oc_case1',-77)==0) end)
        measure('missing',function() assert(GetConvarInt('oc_absent',8)==8) end)
        measure('bool',function() assert(GetConvarInt('oc_case7',-77)==1) end)
        measure('signed',function() assert(GetConvarInt('oc_case4',-77)==-7) end)
        measure('string',function() assert(GetConvar('oc_case2','')=='00000123') end)
        measure('float',function() assert(GetConvarFloat('oc_float',0)==1.5) end)
        measure('timer',function() assert(type(GetGameTimer())=='number') end)
    end
    print('OCPASS')
    Wait(200)
    ExecuteCommand('quit')
end)
