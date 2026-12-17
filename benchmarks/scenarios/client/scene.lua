CreateThread(function()
    while not NetworkIsSessionStarted() do Wait(100) end
    exports.spawnmanager:spawnPlayer({x=215.76,y=-810.12,z=30.73,heading=155.0,model=GetHashKey('a_m_y_business_01')},function()
        CreateThread(function()
            FreezeEntityPosition(PlayerPedId(),true)
            SetWeatherTypeNowPersist('CLEAR')
            NetworkOverrideClockTime(12,0,0)
            local cam=CreateCam('DEFAULT_SCRIPTED_CAMERA',true)
            SetCamCoord(cam,215.76,-810.12,34.0)
            SetCamRot(cam,-8.0,0.0,155.0,2)
            SetCamFov(cam,65.0)
            RenderScriptCams(true,false,0,true,true)
            local function stage(name)
                local w,h=GetActiveScreenResolution()
                TriggerServerEvent('oc:stage',name,w,h)
            end
            stage('spawn')
            Wait(15000)
            local frames={}
            for _,scene in ipairs({'still','city'}) do
                stage(scene)
                local t=GetGameTimer()
                frames[scene]={}
                while GetGameTimer()-t<45000 do
                    NetworkOverrideClockTime(12,0,0)
                    local dt=GetGameTimer()-t
                    if scene=='city' then
                        local f=dt/45000
                        SetCamCoord(cam,215.76-245*f,-810.12-220*f,75.0)
                        SetCamRot(cam,-25.0,0.0,135.0,2)
                    end
                    Wait(0)
                    frames[scene][#frames[scene]+1]=math.floor(GetFrameTime()*1000000+0.5)
                end
            end
            stage('upload')
            RenderScriptCams(false,false,0,true,true)
            DestroyCam(cam,false)
            FreezeEntityPosition(PlayerPedId(),false)
            for _,scene in ipairs({'still','city'}) do
                for i=1,#frames[scene],100 do
                    TriggerServerEvent('oc:frames',scene,i,{table.unpack(frames[scene],i,math.min(i+99,#frames[scene]))})
                    Wait(60)
                end
            end
            TriggerServerEvent('oc:complete',#frames.still,#frames.city)
        end)
    end)
end)
