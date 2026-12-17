local sizes={still=0,city=0}
local owner
RegisterNetEvent('oc:frames',function(scene,index,values)
    if not sizes[scene] or type(values)~='table' or #values>100 or sizes[scene]>=60000 then return end
    owner=owner or source
    if owner~=source or index~=sizes[scene]+1 then return end
    for _,v in ipairs(values) do
        if type(v)~='number' or v%1~=0 or v<=0 or v>60000000 then return end
    end
    sizes[scene]=sizes[scene]+#values
    print('OCFRAMES '..scene..' '..table.concat(values,','))
end)
RegisterNetEvent('oc:complete',function(a,b)
    if source~=owner or sizes.still~=a or sizes.city~=b or a<100 or b<100 then return end
    print('OCPASS')
    DropPlayer(owner, 'OVERCLOCK - capture complete')
    Wait(500)
    ExecuteCommand('quit')
end)

RegisterNetEvent('oc:stage',function(name,w,h)
    if name~='still' and name~='city' and name~='spawn' and name~='upload' then return end
    if type(w)=='number' and type(h)=='number' then print(('OCSTAGE %s %d %d'):format(name,w,h)) end
end)
