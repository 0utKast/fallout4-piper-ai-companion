Scriptname PiperCmdAskScript extends ActiveMagicEffect

Quest Property PiperQuest Auto
Potion Property CommandPotion Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
    if akTarget == Game.GetPlayer()
        if CommandPotion != None
            akTarget.AddItem(CommandPotion, 1, true)
        endif
        PiperCompanionSensorScript kSensor = PiperQuest as PiperCompanionSensorScript
        if kSensor != None
            kSensor.CommandAskWhatDoYouThink()
        endif
    endif
EndEvent
