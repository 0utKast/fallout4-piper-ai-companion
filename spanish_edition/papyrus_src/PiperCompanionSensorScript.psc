Scriptname PiperCompanionSensorScript extends Quest

Potion Property CmdChatItem Auto
Potion Property CmdAskItem Auto
Potion Property CmdStoryItem Auto
Potion Property CmdSummonItem Auto

Actor PiperCachedRef = None
Faction CurrentCompFaction = None
ActorValue AffinityAV = None
ActorValue IsRomanticAV = None
Perk PiperPerkCached = None
Spell LoversEmbraceSpellCached = None
ActorValue RadsAV = None
ActorValue ActionPointsAV = None
Keyword NpcKeywordCached = None
GlobalVariable GameYearGlob = None
GlobalVariable GameMonthGlob = None
GlobalVariable GameDayGlob = None
GlobalVariable GameDaysPassedGlob = None
Form StimpakBaseCached = None
Form RadAwayBaseCached = None
Form BobbyPinBaseCached = None

bool bInitialized = false
bool bWasInCombat = false
bool bWasBleedingOut = false
bool bWasInPowerArmor = false
bool bWasOverEncumbered = false
bool bWasTrespassing = false
bool bWasRadioOn = false
int iLastRadioFreq = 0
bool bWasLocCleared = false
int iHeartbeatCounter = 0
float fLastCombatStartRT = -999.0
float fLastCombatEndRT = -999.0
float fLastHurtRT = -999.0
float fLastPlayerHurtRT = -999.0
float fLastAffinityBarkRT = -999.0
float fLastAffinityVal = -9999.0
float fLastVanillaTalkRT = -999.0
float fLastPlayerPickupRT = -999.0
float fLastPlayerGearRT = -999.0
float fLastPlayerSwimRT = -999.0
float fLastPlayerRadsRT = -999.0
float fLastPlayerDropRT = -999.0
float fLastPlayerSitRT = -999.0
float fLastPlayerGetUpRT = -999.0
float fLastPlayerSleepRT = -999.0
float fLastPlayerWaitRT = -999.0
float fLastPlayerLockRT = -999.0
float fLastPlayerHackRT = -999.0
float fLastPlayerModRT = -999.0
float fLastPlayerSneakRT = -999.0
float fLastPlayerPART = -999.0
float fLastPlayerEncumbRT = -999.0
float fLastPlayerTrespassRT = -999.0
float fLastPlayerRadioRT = -999.0
float fLastLocClearedRT = -999.0
float fLastPlayerFallRT = -999.0
float fLastPlayerVertRT = -999.0
float fLastPlayerCrippleRT = -999.0
float fLastAllyHealRT = -999.0
float fLastAllyHurtRT = -999.0
float fLastSilenceSentRT = -999.0
float fLastOurSayCallRT = -999.0
float fLastGameTime = -1.0
int iPrevTickLoc = 0
int iLastPlayerHP = 100
int iLastPlayerRads = 0
int iLastLocFID = 0
int iLastPiperWeapFID = 0
int iLastPiperArmorFID = 0
int iLastGivenItemFID = 0
string sLastGivenItemKind = ""
int iLastPlayerWeapFID = 0
int iLastPlayerArmorFID = 0
int iLastPlayerGearFID = 0
string sLastPlayerGearKind = ""
int iLastPlayerPickupFID = 0
string sLastPlayerPickupKind = ""
int iLastPlayerPickupCount = 1
int iLastPlayerPickupVal = 0
int iPlayerPickupBatchTotal = 0
int iBestPickupScore = -1
float fPickupWindowStartRT = -999.0
float fLockDetectedRT = -999.0
float fHackDetectedRT = -999.0
Form MapMarkerBaseCached = None
bool bLookAtActive = false
string sLastHealerRole = "player"
int iLastHealerFID = 0
string sLastHealTargetRole = "ally"
float fLastPlayerDirectHealRT = -999.0
float fLastPlayerPotionUsedRT = -999.0
int iLastPiperHP = 100
int iLastDroppedItemFID = 0
int iLastFurnitureFID = 0
int iLastLocksPicked = -1
int iLastComputersHacked = -1
int iLastModsCrafted = -1
int iSitModsBaseline = 0
int iLastSleepWaitHours = 1
bool bRemoteEventsRegistered = false
int iSensorEventsVersion = 0
int iLastTelemetryLocFID = -1
int iLastTelemetryCellFID = -1
float fLastTelemetrySyncRT = -999.0
bool bModCompanionBasesProbed = false
int iCachedIvyBaseFID1 = 0
int iCachedIvyBaseFID2 = 0
int iCachedJakeBaseFID = 0
int iCachedLucyBaseFID1 = 0
int iCachedLucyBaseFID2 = 0
int iCachedHeatherBaseFID1 = 0
int iCachedHeatherBaseFID2 = 0

int iTimerStartup = 1
int iTimerLoop = 2
int iTimerLipSync = 3
int iTimerLipFallback = 4
int iTimerItemGiven = 5
int iTimerLipFallback2 = 6
int iTimerPlayerPickup = 7
int iTimerPlayerGear = 8
int iTimerPlayerSwim = 9
int iTimerPlayerRads = 10
int iTimerPlayerDrop = 11
int iTimerPlayerSit = 12
int iTimerPlayerGetUp = 13
int iTimerPlayerSleep = 14
int iTimerPlayerLock = 15
int iTimerPlayerHack = 16
int iTimerPlayerMod = 17
int iTimerPlayerWait = 18
int iTimerAllyHealed = 19
int iTimerAllyHurt = 20
int iTimerPlayerSneak = 21
int iTimerPlayerPA = 22
int iTimerPlayerEncumb = 23
int iTimerPlayerTrespass = 24
int iTimerPlayerRadio = 25
int iTimerLocCleared = 26
int iTimerPlayerFall = 27
int iTimerPlayerVert = 28
int iTimerPlayerCripple = 29
int iTimerLocArrived = 30
int iTimerQuestProg = 31
int iTimerCombatEnd = 32
int iTimerWeatherChanged = 33
int iTimerEnvShift = 34

Sound LipTriggerCached = None
Topic LipDynamicCached = None
Topic LipShortCached = None
Topic LipLongCached = None
Topic LipAltCached = None
Topic LipStopCached = None
Keyword LipKwDynamicCached = None
Keyword LipKwShortCached = None
Keyword LipKwLongCached = None
Keyword LipKwAltCached = None
Keyword LipKwStopCached = None
Quest VoiceDriverQuestCached = None
bool bDedicatedVoiceDriverOn = false
bool bAltLipSlot = false
int iLipSlotIndex = 0
bool bWasAILipSyncing = false
bool bSayAckLoggedForCurrent = false
int iLipPulseCount = 0
float fLastLookAtStartRT = -999.0
float fLastLipEndRT = -999.0
float fLastCombatKillRT = -999.0
float fLastCombatTauntRT = -999.0
int iLastTotalKills = -1
Actor kTrackedEnemy1 = None
Actor kTrackedEnemy2 = None
Actor kTrackedEnemy3 = None
Actor kLastKilledEnemy = None
string sLastKillerRole = "player"
int iLastKillerFID = 0
int iLastKilledEnemyFID = 0
int iLastKilledEnemyRaceFID = 0
string sLastKilledEnemyFaction = ""
bool bLastKilledEnemyPA = false
int iLastKilledEnemyWeapFID = 0
int iLastCombatEnemyFID = 0
int iLastCombatEnemyRaceFID = 0
string sLastCombatEnemyFaction = ""
bool bLastCombatEnemyPA = false
int iLastCombatEnemyWeapFID = 0
bool bEnemyFactionsProbed = false
Faction kFacForged = None
Faction kFacRaider = None
Faction kFacGunner = None
Faction kFacTriggerman = None
Faction kFacCoA = None
Faction kFacBoS = None
Faction kFacSynth = None
Faction kFacInstitute = None
Faction kFacRailroad = None
Faction kFacMinutemen = None
Faction kFacScavenger = None
Faction kFacScavenger2 = None
Faction kFacSuperMutant = None
Faction kFacFeralGhoul = None
int iLastAllyEventFID = 0
int iLastAllyEventRaceFID = 0

Actor kPartyComp1 = None
Actor kPartyComp2 = None
Actor kPartyComp3 = None
Actor kPartyComp4 = None
int iPartyComp1HP = 100
int iPartyComp2HP = 100
int iPartyComp3HP = 100
int iPartyComp4HP = 100
bool bPartyComp1Bleed = false
bool bPartyComp2Bleed = false
bool bPartyComp3Bleed = false
bool bPartyComp4Bleed = false

Actor kNotable1 = None
Actor kNotable2 = None
Actor kNotable3 = None
Actor kNotable4 = None
Actor kNotable5 = None

Quest[] BaseQuestsA
Quest[] BaseQuestsB
Quest[] DLCQuests
int[] DLCQuestPluginCode
int[] DLCQuestLocalFID
int[] ObjCheckIDsA
int[] ObjCheckIDsB
Quest[] DynamicModQuests
bool bQuestArraysReady = false
string sCachedQuestsJson = ""
int iQuestPollTick = 0
int iLastBuiltObjSig = 0
int iCurTopQuestFID = 0
int iCurTopQuestStage = 0
int iCurTopObjSig = 0
int iCurFoundActiveCount = 0
int iLastPrimaryQuestFID = 0
int iLastPrimaryQuestStage = -1
int iLastPrimaryObjSig = -1
int iLastActiveQuestCount = -1
float fLastQuestProgRT = -999.0
float fLastLocArrivedRT = -999.0
float fLocChangeDetectedRT = -999.0

bool bHasCachedWorldMeta = false
float fLastPartySpatialScanRT = -999.0
ActorValue[] StoryAVs
string sCachedPartyJson = ""
string sCachedNotablesJson = ""
string sCachedStoryFlags = "[]"
string sCachedNearbyJson = ""
int iCachedMarkerFID = 0
int iCachedMarkerDistM = -1
string sCachedMarkerDir = ""
int iCachedWthrFID = 0
int iCachedWthrClass = 0
int iCachedOutWthrFID = 0
int iCachedOutWthrClass = 0
int iCachedWthrTrans = 100
int iCachedGameYear = 2287
int iCachedGameMonth = 10
int iCachedGameDay = 23
int iCachedDaysPassed = 1
int iCachedDifficulty = 2
int iCachedLightLevel = 75
int iCachedPlayerLevel = 1
int iCachedPlayerAP = 100
int iCachedPlayerCaps = 0
int iCachedStimpaks = 0
int iCachedRadAway = 0
int iCachedBobbyPins = 0
int iCachedLocsDisc = 0
int iCachedQuestsDone = 0
int iCachedWorkshops = 0
int iCachedPiperAffinity = 0
bool bCachedPiperRomantic = false
bool bCachedGiftOfGab = false
bool bCachedLoversEmbrace = false
bool bLastGiftOfGab = false
bool bLastRomantic = false
bool bBondFlagsSeeded = false
bool bOurSayStarted = false
int iOurSaySeq = 0
string sLastEvSrc = ""
float fLastEvDetectRT = -999.0
float fLastDiagRT = -999.0
string sCachedGameHour = "12:00"
bool bCachedInterior = false
int iCachedWSFID = 0
int iCachedPlayerWeapFID = 0
int iCachedPiperWeapFID = 0
int iCachedPiperDistM = 2
bool bCachedPiperActive = false
bool bLastVanillaBusy = false
bool bRestraintSanitized = false
float fLastPartyRefreshRT = -999.0
float fLastSnapshotEmitRT = -999.0
int iRadRegTick = 0
bool bOnKillBusy = false
float fLastLipPollRT = -999.0
float fLastQuestCacheRT = -999.0
bool bWasInMenu = false
float fCombatEndPendingRT = -999.0
int iLastSeenWthrClass = -1
int iLastSeenWthrFID = 0
float fLastWeatherEvtRT = -999.0
int iLastTimePeriod = -1
bool bWasDarkPlace = false
float fLastEnvShiftRT = -999.0
bool bLastArrivedInterior = false
int iLastArrivedCellFID = 0
string sEnvShiftKind = ""
float fLastReactiveEmitRT = -999.0
float fLastFullTelemetryRT = -999.0
float fLastLipSafeCheckRT = -999.0
bool bCachedLipSafe = false
int iLastLoopMs = 0
Quest[] CachedActiveQuests
int[] CachedActiveStages
int[] CachedActiveObjSigs
bool[] CachedActiveFlags
string[] CachedActiveJson
float[] CachedActiveBuiltRT
Quest[] ObservedRunningQuests
int[] ObservedRunningPCodes
int[] ObservedRunningEmitFIDs
int[] ReportedCompletedFidsA
int[] ReportedCompletedFidsB
int iReportedCompletedCountA = 0
int iReportedCompletedCountB = 0
bool bCompletedBaselineReady = false
int iLastQuestsCompletedStat = -1

Function EmitDiag(string asEv, string asSrc, string asAction, string asReason, float afSinceLast, bool abPiperTalking, bool abInCombat)
    float fNowD = Utility.GetCurrentRealTime()
    if asAction == "skipped" && asEv == "combat_taunt" && fLastDiagRT > 0.0 && fNowD >= fLastDiagRT && (fNowD - fLastDiagRT) < 4.0
        return
    endif
    fLastDiagRT = fNowD
    int iSinceMs = (afSinceLast * 1000.0) as int
    string sDiag = "{\"ev\":\"" + asEv + "\",\"src\":\"" + asSrc + "\",\"action\":\"" + asAction + "\",\"reason\":\"" + asReason + "\",\"since_ms\":" + iSinceMs + ",\"piper_talking\":" + BoolToJson(abPiperTalking) + ",\"in_combat\":" + BoolToJson(abInCombat) + ",\"rt\":" + fNowD + "}"
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_DIAG] " + sDiag)
EndFunction

bool Function IsVanillaDialogueActive(Actor akPlayer, Actor akPiper)
    if akPlayer == None || akPiper == None
        return false
    endif
    if IsActiveSceneBlockingSpeech(akPiper, akPlayer)
        return true
    endif
    if akPlayer.IsInCombat() || akPiper.IsInCombat()
        return false
    endif
    if akPlayer.IsTalking()
        return true
    endif
    return false
EndFunction

Function ClearCompanionLookAtIfActive(Actor akComp)
    if akComp != None
        if !bRestraintSanitized || bLookAtActive || fLastLookAtStartRT > 0.0
            akComp.SetRestrained(false)
            bRestraintSanitized = true
        endif
        if bLookAtActive || fLastLookAtStartRT > 0.0
            akComp.ClearLookAt()
        endif
    endif
    bLookAtActive = false
    fLastLookAtStartRT = -999.0
    bAltLipSlot = false
EndFunction

bool Function IsCompanionInSpeechRange(Actor akComp, Actor akPlayer, float afMaxDist)
    if akComp == None || akPlayer == None
        return false
    endif
    Cell kPCell = akPlayer.GetParentCell()
    Cell kCCell = akComp.GetParentCell()
    if kPCell != None && kCCell != None && kPCell != kCCell
        if kPCell.IsInterior() || kCCell.IsInterior()
            return false
        endif
        if akComp.GetWorldSpace() != akPlayer.GetWorldSpace()
            return false
        endif
    endif
    return akPlayer.GetDistance(akComp) <= afMaxDist
EndFunction

string Function GetSceneBlockingReason(Actor akComp, Actor akPlayer)
    if akComp == None || akPlayer == None
        return "null_actor"
    endif
    if akComp.IsInDialogueWithPlayer()
        return "piper_in_dialogue"
    endif
    Actor kDT = akPlayer.GetDialogueTarget()
    if kDT != None && kDT.IsInDialogueWithPlayer()
        return "player_dialogue_target"
    endif
    bool bCombatNow = akPlayer.IsInCombat() || akComp.IsInCombat()
    if !bCombatNow && akPlayer.IsInScene() && akPlayer.IsTalking()
        return "player_scene_talking"
    endif
    return ""
EndFunction

bool Function IsActiveSceneBlockingSpeech(Actor akComp, Actor akPlayer)
    return GetSceneBlockingReason(akComp, akPlayer) != ""
EndFunction

Function UpdateGentleSpeechLookAt(Actor akComp, Actor akPlayer)
    if akComp == None || akPlayer == None
        return
    endif
    if akComp.IsDead() || akComp.IsBleedingOut() || IsActiveSceneBlockingSpeech(akComp, akPlayer) || akComp.IsInCombat() || akPlayer.IsInCombat() || akComp.GetCombatState() != 0
        ClearCompanionLookAtIfActive(akComp)
        return
    endif
    if !IsCompanionInSpeechRange(akComp, akPlayer, 650.0) || akPlayer.IsSprinting()
        ClearCompanionLookAtIfActive(akComp)
        return
    endif
    ; Never call SetAngle or SetRestrained(true): let Piper's native AI package walk/turn naturally without fighting engine locomotion
    akComp.SetRestrained(false)
    float fPlayerHeadingToComp = Math.Abs(akPlayer.GetHeadingAngle(akComp))
    float fAbsCompHeading = Math.Abs(akComp.GetHeadingAngle(akPlayer))
    float fNow = Utility.GetCurrentRealTime()
    if fAbsCompHeading <= 105.0 || fPlayerHeadingToComp <= 80.0
        if !bLookAtActive || fLastLookAtStartRT <= 0.0 || fNow < fLastLookAtStartRT || (fNow - fLastLookAtStartRT) >= 4.0
            akComp.SetHeadTracking(true)
            akComp.SetLookAt(akPlayer, false)
            bLookAtActive = true
            fLastLookAtStartRT = fNow
        endif
    elseif bLookAtActive
        akComp.ClearLookAt()
        bLookAtActive = false
        fLastLookAtStartRT = -999.0
    endif
EndFunction

Function StopCompanionLipSync(Actor akComp, Actor akPlayer)
    bWasAILipSyncing = false
    bOurSayStarted = false
    bSayAckLoggedForCurrent = false
    fLastLipSafeCheckRT = -999.0
    iLipPulseCount = 0
    CancelTimer(iTimerLipFallback)
    CancelTimer(iTimerLipFallback2)
    ClearCompanionLookAtIfActive(akComp)
    if akComp == None || akPlayer == None || akComp.IsDead() || akComp.IsBleedingOut() || IsActiveSceneBlockingSpeech(akComp, akPlayer)
        return
    endif
    if !IsCompanionInSpeechRange(akComp, akPlayer, 3200.0)
        return
    endif
    if LipStopCached == None
        LipStopCached = Game.GetFormFromFile(0x0008E4, "PiperCompanionAI.esp") as Topic
    endif
    if LipStopCached != None
        akComp.Say(LipStopCached, None, false, None)
    endif
EndFunction

Function TriggerCompanionLipSync(Actor akComp, Actor akPlayer, bool abUseLongFallback, bool abAlreadyChecked = false)
    if akComp == None || akPlayer == None
        return
    endif
    if !abAlreadyChecked
        if akComp.IsDead() || akComp.IsBleedingOut() || IsActiveSceneBlockingSpeech(akComp, akPlayer)
            return
        endif
        if !IsCompanionInSpeechRange(akComp, akPlayer, 3200.0)
            return
        endif
        if akComp.IsTalking()
            return
        endif
    endif
    if LipDynamicCached == None
        LipDynamicCached = Game.GetFormFromFile(0x0008E0, "PiperCompanionAI.esp") as Topic
    endif
    if LipShortCached == None
        LipShortCached = Game.GetFormFromFile(0x0008E1, "PiperCompanionAI.esp") as Topic
    endif
    if LipLongCached == None
        LipLongCached = Game.GetFormFromFile(0x0008E2, "PiperCompanionAI.esp") as Topic
    endif
    if LipAltCached == None
        LipAltCached = Game.GetFormFromFile(0x0008E3, "PiperCompanionAI.esp") as Topic
    endif
    Topic kChosen = LipDynamicCached
    if iLipSlotIndex == 1 && LipShortCached != None
        kChosen = LipShortCached
    elseif iLipSlotIndex == 2 && LipLongCached != None
        kChosen = LipLongCached
    elseif iLipSlotIndex == 3 && LipAltCached != None
        kChosen = LipAltCached
    endif
    iLipSlotIndex += 1
    if iLipSlotIndex > 3
        iLipSlotIndex = 0
    endif
    if kChosen != None
        bOurSayStarted = true
        bSayAckLoggedForCurrent = false
        fLastOurSayCallRT = Utility.GetCurrentRealTime()
        iOurSaySeq += 1
        akComp.Say(kChosen, None, false, None)
        StartTimer(0.28, iTimerLipFallback)
        StartTimer(0.48, iTimerLipFallback2)
    endif
EndFunction

bool Function IsSpeechWindowBusy(float afNow)
    if bWasAILipSyncing || bOurSayStarted
        return true
    endif
    if fLastReactiveEmitRT > 0.0 && afNow >= fLastReactiveEmitRT && (afNow - fLastReactiveEmitRT) < 12.0
        return true
    endif
    return false
EndFunction

bool Function IsDedicatedVoiceDriverActive()
    if VoiceDriverQuestCached == None
        VoiceDriverQuestCached = Game.GetFormFromFile(0x000801, "PiperCompanionAI.esp") as Quest
    endif
    if VoiceDriverQuestCached != None
        if !VoiceDriverQuestCached.IsRunning()
            VoiceDriverQuestCached.Start()
        endif
        bDedicatedVoiceDriverOn = VoiceDriverQuestCached.IsRunning()
        return bDedicatedVoiceDriverOn
    endif
    bDedicatedVoiceDriverOn = false
    return false
EndFunction

Function ScheduleLipSyncPulses()
    if IsDedicatedVoiceDriverActive()
        return
    endif
    if !bWasAILipSyncing && !bOurSayStarted
        float fNowSP = Utility.GetCurrentRealTime()
        if fLastLipPollRT <= 0.0 || fNowSP < fLastLipPollRT || (fNowSP - fLastLipPollRT) > 0.25
            StartTimer(0.08, iTimerLipSync)
        endif
    endif
EndFunction

Function CooperativeLipPoll(Actor akPlayer, Actor akComp)
    if akPlayer == None || akComp == None || IsDedicatedVoiceDriverActive()
        return
    endif
    float fNowCP = Utility.GetCurrentRealTime()
    if fLastLipPollRT <= 0.0 || fNowCP < fLastLipPollRT || (fNowCP - fLastLipPollRT) >= 0.14
        fLastLipPollRT = fNowCP
        PollAILipSync(akPlayer, akComp, true)
    endif
EndFunction

Function PollAILipSync(Actor akPlayer, Actor akComp, bool abAllowTrigger = true)
    if akPlayer == None || akComp == None || IsDedicatedVoiceDriverActive()
        return
    endif
    if Utility.IsInMenuMode()
        ClearCompanionLookAtIfActive(akComp)
        bWasAILipSyncing = false
        bOurSayStarted = false
        fLastLipSafeCheckRT = -999.0
        return
    endif
    if akComp.IsInDialogueWithPlayer()
        ClearCompanionLookAtIfActive(akComp)
        bWasAILipSyncing = false
        bOurSayStarted = false
        bCachedLipSafe = false
        fLastLipSafeCheckRT = -999.0
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fLastLipSafeCheckRT <= 0.0 || fNow < fLastLipSafeCheckRT || (fNow - fLastLipSafeCheckRT) >= 1.2
        fLastLipSafeCheckRT = fNow
        bCachedLipSafe = !akComp.IsDead() && !akComp.IsBleedingOut() && !IsActiveSceneBlockingSpeech(akComp, akPlayer) && IsCompanionInSpeechRange(akComp, akPlayer, 3200.0)
    endif
    if !bCachedLipSafe
        ClearCompanionLookAtIfActive(akComp)
        bWasAILipSyncing = false
        bOurSayStarted = false
        return
    endif
    if bLookAtActive || fLastLookAtStartRT > 0.0
        if akComp.IsInCombat() || akPlayer.IsInCombat() || akComp.GetCombatState() != 0
            ClearCompanionLookAtIfActive(akComp)
        endif
    endif
    if akComp.IsTalking()
        ; Silent poll .fuz is 0.046s (async IsTalking flag can linger ~0.10-0.18s); real AI clauses are >= 0.5s. Require bOurSayStarted + [0.26s..4.50s] so silent poll .fuz or vanilla combat taunts never fake [PIPER_SAY_ACK]!
        if bOurSayStarted && fLastOurSayCallRT > 0.0 && fNow >= fLastOurSayCallRT
            float fElapsedSay = fNow - fLastOurSayCallRT
            if fElapsedSay >= 0.26 && (bWasAILipSyncing || fElapsedSay <= 4.50) && fElapsedSay < 15.0
                if !bSayAckLoggedForCurrent
                    bSayAckLoggedForCurrent = true
                    Debug.OpenUserLog("PiperCompanionBridge")
                    Debug.TraceUser("PiperCompanionBridge", "[PIPER_SAY_ACK] slot=" + iLipSlotIndex + " seq=" + iOurSaySeq + " rt=" + fNow)
                endif
                bWasAILipSyncing = true
                UpdateGentleSpeechLookAt(akComp, akPlayer)
            endif
        endif
        return
    endif
    ; Keep bOurSayStarted armed during FO4's async Say() startup window (< 0.22s) so PollAILipSync never re-calls Say() early!
    if bOurSayStarted && fLastOurSayCallRT > 0.0 && fNow >= fLastOurSayCallRT && (fNow - fLastOurSayCallRT) < 0.22
        return
    endif
    bOurSayStarted = false
    if bWasAILipSyncing
        bWasAILipSyncing = false
        bSayAckLoggedForCurrent = false
        fLastLipEndRT = fNow
    endif
    if !abAllowTrigger
        return
    endif
    ; Keep LookAt steady across short inter-clause pauses (< 2.2s) instead of toggling ClearLookAt/SetLookAt
    if fLastLipEndRT > 0.0 && fNow >= fLastLipEndRT && (fNow - fLastLipEndRT) < 2.2
        TriggerCompanionLipSync(akComp, akPlayer, false, true)
        return
    endif
    ClearCompanionLookAtIfActive(akComp)
    TriggerCompanionLipSync(akComp, akPlayer, false, true)
EndFunction

Function ApplyEngineRuntimeINIFixes()
    Utility.SetINIBool("bAlwaysActive:General", true)
    Utility.SetINIBool("bPauseOnAltTab:General", false)
    Utility.SetINIBool("bInvalidateOlderFiles:Archive", true)
    Utility.SetINIBool("bEnableLogging:Papyrus", true)
    Utility.SetINIBool("bEnableTrace:Papyrus", true)
EndFunction

Actor Function GetPiperActor()
    if PiperCachedRef == None
        PiperCachedRef = Game.GetFormFromFile(0x00002F1F, "Fallout4.esm") as Actor
    endif
    return PiperCachedRef
EndFunction

bool Function IsPiperActiveCompanion(Actor akPlayer, Actor akPiper)
    if akPiper == None || akPlayer == None
        return false
    endif
    if akPiper.IsPlayerTeammate()
        return true
    endif
    if CurrentCompFaction == None
        CurrentCompFaction = Game.GetFormFromFile(0x00023C01, "Fallout4.esm") as Faction
    endif
    if CurrentCompFaction != None && akPiper.IsInFaction(CurrentCompFaction)
        return true
    endif
    if IsCompanionInSpeechRange(akPiper, akPlayer, 1800.0)
        return true
    endif
    return false
EndFunction

Function InitQuestArrays()
    BaseQuestsA = new Quest[100]
    BaseQuestsA[0] = Game.GetForm(0x0001CB51) as Quest
    BaseQuestsA[1] = Game.GetForm(0x0001CC2A) as Quest
    BaseQuestsA[2] = Game.GetForm(0x0001D727) as Quest
    BaseQuestsA[3] = Game.GetForm(0x0001F25E) as Quest
    BaseQuestsA[4] = Game.GetForm(0x0002074B) as Quest
    BaseQuestsA[5] = Game.GetForm(0x0002125F) as Quest
    BaseQuestsA[6] = Game.GetForm(0x000229E5) as Quest
    BaseQuestsA[7] = Game.GetForm(0x000229E6) as Quest
    BaseQuestsA[8] = Game.GetForm(0x000229E7) as Quest
    BaseQuestsA[9] = Game.GetForm(0x000229E9) as Quest
    BaseQuestsA[10] = Game.GetForm(0x000229EB) as Quest
    BaseQuestsA[11] = Game.GetForm(0x000229EC) as Quest
    BaseQuestsA[12] = Game.GetForm(0x000229EE) as Quest
    BaseQuestsA[13] = Game.GetForm(0x000229F6) as Quest
    BaseQuestsA[14] = Game.GetForm(0x000229F7) as Quest
    BaseQuestsA[15] = Game.GetForm(0x000229FC) as Quest
    BaseQuestsA[16] = Game.GetForm(0x000229FD) as Quest
    BaseQuestsA[17] = Game.GetForm(0x000229FE) as Quest
    BaseQuestsA[18] = Game.GetForm(0x00022A00) as Quest
    BaseQuestsA[19] = Game.GetForm(0x00022A02) as Quest
    BaseQuestsA[20] = Game.GetForm(0x00022A04) as Quest
    BaseQuestsA[21] = Game.GetForm(0x00022A05) as Quest
    BaseQuestsA[22] = Game.GetForm(0x00022A07) as Quest
    BaseQuestsA[23] = Game.GetForm(0x00022A08) as Quest
    BaseQuestsA[24] = Game.GetForm(0x00022A0A) as Quest
    BaseQuestsA[25] = Game.GetForm(0x000254B7) as Quest
    BaseQuestsA[26] = Game.GetForm(0x0002633E) as Quest
    BaseQuestsA[27] = Game.GetForm(0x00026340) as Quest
    BaseQuestsA[28] = Game.GetForm(0x00027411) as Quest
    BaseQuestsA[29] = Game.GetForm(0x00027556) as Quest
    BaseQuestsA[30] = Game.GetForm(0x000284BC) as Quest
    BaseQuestsA[31] = Game.GetForm(0x00028657) as Quest
    BaseQuestsA[32] = Game.GetForm(0x000289E4) as Quest
    BaseQuestsA[33] = Game.GetForm(0x0002B4BD) as Quest
    BaseQuestsA[34] = Game.GetForm(0x0002B4E9) as Quest
    BaseQuestsA[35] = Game.GetForm(0x0002BDE6) as Quest
    BaseQuestsA[36] = Game.GetForm(0x0002BDE9) as Quest
    BaseQuestsA[37] = Game.GetForm(0x0002BEED) as Quest
    BaseQuestsA[38] = Game.GetForm(0x0002BEF6) as Quest
    BaseQuestsA[39] = Game.GetForm(0x0002BEF9) as Quest
    BaseQuestsA[40] = Game.GetForm(0x0002BF20) as Quest
    BaseQuestsA[41] = Game.GetForm(0x0002BF21) as Quest
    BaseQuestsA[42] = Game.GetForm(0x0002C59B) as Quest
    BaseQuestsA[43] = Game.GetForm(0x0002C8CB) as Quest
    BaseQuestsA[44] = Game.GetForm(0x0002FD6A) as Quest
    BaseQuestsA[45] = Game.GetForm(0x00030854) as Quest
    BaseQuestsA[46] = Game.GetForm(0x00033520) as Quest
    BaseQuestsA[47] = Game.GetForm(0x00033527) as Quest
    BaseQuestsA[48] = Game.GetForm(0x00035D03) as Quest
    BaseQuestsA[49] = Game.GetForm(0x0003A457) as Quest
    BaseQuestsA[50] = Game.GetForm(0x0003DF95) as Quest
    BaseQuestsA[51] = Game.GetForm(0x0003E0C1) as Quest
    BaseQuestsA[52] = Game.GetForm(0x00043275) as Quest
    BaseQuestsA[53] = Game.GetForm(0x0004402C) as Quest
    BaseQuestsA[54] = Game.GetForm(0x000456E8) as Quest
    BaseQuestsA[55] = Game.GetForm(0x000457C6) as Quest
    BaseQuestsA[56] = Game.GetForm(0x000459D2) as Quest
    BaseQuestsA[57] = Game.GetForm(0x000482CD) as Quest
    BaseQuestsA[58] = Game.GetForm(0x00048516) as Quest
    BaseQuestsA[59] = Game.GetForm(0x0004AD05) as Quest
    BaseQuestsA[60] = Game.GetForm(0x000502AC) as Quest
    BaseQuestsA[61] = Game.GetForm(0x000503B8) as Quest
    BaseQuestsA[62] = Game.GetForm(0x000503B9) as Quest
    BaseQuestsA[63] = Game.GetForm(0x000537FC) as Quest
    BaseQuestsA[64] = Game.GetForm(0x000537FF) as Quest
    BaseQuestsA[65] = Game.GetForm(0x00055BE4) as Quest
    BaseQuestsA[66] = Game.GetForm(0x0005691C) as Quest
    BaseQuestsA[67] = Game.GetForm(0x0005DDAB) as Quest
    BaseQuestsA[68] = Game.GetForm(0x0005DEE4) as Quest
    BaseQuestsA[69] = Game.GetForm(0x0005E51F) as Quest
    BaseQuestsA[70] = Game.GetForm(0x0005FD90) as Quest
    BaseQuestsA[71] = Game.GetForm(0x00064EC7) as Quest
    BaseQuestsA[72] = Game.GetForm(0x0006B500) as Quest
    BaseQuestsA[73] = Game.GetForm(0x0006F5C1) as Quest
    BaseQuestsA[74] = Game.GetForm(0x0006FA37) as Quest
    BaseQuestsA[75] = Game.GetForm(0x000704F4) as Quest
    BaseQuestsA[76] = Game.GetForm(0x0007CC61) as Quest
    BaseQuestsA[77] = Game.GetForm(0x00098136) as Quest
    BaseQuestsA[78] = Game.GetForm(0x000986C7) as Quest
    BaseQuestsA[79] = Game.GetForm(0x00099848) as Quest
    BaseQuestsA[80] = Game.GetForm(0x0009FF4E) as Quest
    BaseQuestsA[81] = Game.GetForm(0x000A1412) as Quest
    BaseQuestsA[82] = Game.GetForm(0x000A274B) as Quest
    BaseQuestsA[83] = Game.GetForm(0x000A8257) as Quest
    BaseQuestsA[84] = Game.GetForm(0x000A8258) as Quest
    BaseQuestsA[85] = Game.GetForm(0x000A8BAF) as Quest
    BaseQuestsA[86] = Game.GetForm(0x000AA778) as Quest
    BaseQuestsA[87] = Game.GetForm(0x000AC7B3) as Quest
    BaseQuestsA[88] = Game.GetForm(0x000ADCE5) as Quest
    BaseQuestsA[89] = Game.GetForm(0x000AE51C) as Quest
    BaseQuestsA[90] = Game.GetForm(0x000B1752) as Quest
    BaseQuestsA[91] = Game.GetForm(0x000B1D79) as Quest
    BaseQuestsA[92] = Game.GetForm(0x000B1F1C) as Quest
    BaseQuestsA[93] = Game.GetForm(0x000B1F1D) as Quest
    BaseQuestsA[94] = Game.GetForm(0x000B26C2) as Quest
    BaseQuestsA[95] = Game.GetForm(0x000B2D47) as Quest
    BaseQuestsA[96] = Game.GetForm(0x000B2D48) as Quest
    BaseQuestsA[97] = Game.GetForm(0x000B3E82) as Quest
    BaseQuestsA[98] = Game.GetForm(0x000B8464) as Quest
    BaseQuestsA[99] = Game.GetForm(0x000B926A) as Quest
    BaseQuestsB = new Quest[88]
    BaseQuestsB[0] = Game.GetForm(0x000B926B) as Quest
    BaseQuestsB[1] = Game.GetForm(0x000B9F9D) as Quest
    BaseQuestsB[2] = Game.GetForm(0x000BACFF) as Quest
    BaseQuestsB[3] = Game.GetForm(0x000BAD00) as Quest
    BaseQuestsB[4] = Game.GetForm(0x000BDB04) as Quest
    BaseQuestsB[5] = Game.GetForm(0x000C30DC) as Quest
    BaseQuestsB[6] = Game.GetForm(0x000C44D7) as Quest
    BaseQuestsB[7] = Game.GetForm(0x000C8675) as Quest
    BaseQuestsB[8] = Game.GetForm(0x000C97A8) as Quest
    BaseQuestsB[9] = Game.GetForm(0x000CF3E2) as Quest
    BaseQuestsB[10] = Game.GetForm(0x000CFF72) as Quest
    BaseQuestsB[11] = Game.GetForm(0x000D1EB2) as Quest
    BaseQuestsB[12] = Game.GetForm(0x000DDFDB) as Quest
    BaseQuestsB[13] = Game.GetForm(0x000DFB3C) as Quest
    BaseQuestsB[14] = Game.GetForm(0x000E2058) as Quest
    BaseQuestsB[15] = Game.GetForm(0x000E477F) as Quest
    BaseQuestsB[16] = Game.GetForm(0x000EB268) as Quest
    BaseQuestsB[17] = Game.GetForm(0x000EBE71) as Quest
    BaseQuestsB[18] = Game.GetForm(0x000EDCEF) as Quest
    BaseQuestsB[19] = Game.GetForm(0x000EDE28) as Quest
    BaseQuestsB[20] = Game.GetForm(0x000F0D8C) as Quest
    BaseQuestsB[21] = Game.GetForm(0x000F7933) as Quest
    BaseQuestsB[22] = Game.GetForm(0x000FCB15) as Quest
    BaseQuestsB[23] = Game.GetForm(0x000FDC8C) as Quest
    BaseQuestsB[24] = Game.GetForm(0x001069A9) as Quest
    BaseQuestsB[25] = Game.GetForm(0x00106F05) as Quest
    BaseQuestsB[26] = Game.GetForm(0x001073CE) as Quest
    BaseQuestsB[27] = Game.GetForm(0x00107A1C) as Quest
    BaseQuestsB[28] = Game.GetForm(0x00108EC0) as Quest
    BaseQuestsB[29] = Game.GetForm(0x00109D73) as Quest
    BaseQuestsB[30] = Game.GetForm(0x0010B654) as Quest
    BaseQuestsB[31] = Game.GetForm(0x0010C64A) as Quest
    BaseQuestsB[32] = Game.GetForm(0x0010C64B) as Quest
    BaseQuestsB[33] = Game.GetForm(0x0010C64C) as Quest
    BaseQuestsB[34] = Game.GetForm(0x0010CB94) as Quest
    BaseQuestsB[35] = Game.GetForm(0x0010D5A7) as Quest
    BaseQuestsB[36] = Game.GetForm(0x0011132D) as Quest
    BaseQuestsB[37] = Game.GetForm(0x001120DE) as Quest
    BaseQuestsB[38] = Game.GetForm(0x001160B3) as Quest
    BaseQuestsB[39] = Game.GetForm(0x0011B36E) as Quest
    BaseQuestsB[40] = Game.GetForm(0x0012221F) as Quest
    BaseQuestsB[41] = Game.GetForm(0x00122220) as Quest
    BaseQuestsB[42] = Game.GetForm(0x00122221) as Quest
    BaseQuestsB[43] = Game.GetForm(0x001243D6) as Quest
    BaseQuestsB[44] = Game.GetForm(0x001323AB) as Quest
    BaseQuestsB[45] = Game.GetForm(0x001338B9) as Quest
    BaseQuestsB[46] = Game.GetForm(0x001357DB) as Quest
    BaseQuestsB[47] = Game.GetForm(0x00136329) as Quest
    BaseQuestsB[48] = Game.GetForm(0x0013A33D) as Quest
    BaseQuestsB[49] = Game.GetForm(0x0013C640) as Quest
    BaseQuestsB[50] = Game.GetForm(0x0014182C) as Quest
    BaseQuestsB[51] = Game.GetForm(0x0014191C) as Quest
    BaseQuestsB[52] = Game.GetForm(0x00142434) as Quest
    BaseQuestsB[53] = Game.GetForm(0x00145F1A) as Quest
    BaseQuestsB[54] = Game.GetForm(0x00146C84) as Quest
    BaseQuestsB[55] = Game.GetForm(0x0014A34A) as Quest
    BaseQuestsB[56] = Game.GetForm(0x0014B02C) as Quest
    BaseQuestsB[57] = Game.GetForm(0x0014B717) as Quest
    BaseQuestsB[58] = Game.GetForm(0x00150577) as Quest
    BaseQuestsB[59] = Game.GetForm(0x001533A9) as Quest
    BaseQuestsB[60] = Game.GetForm(0x00157577) as Quest
    BaseQuestsB[61] = Game.GetForm(0x00157CA5) as Quest
    BaseQuestsB[62] = Game.GetForm(0x0015BD39) as Quest
    BaseQuestsB[63] = Game.GetForm(0x0015F03F) as Quest
    BaseQuestsB[64] = Game.GetForm(0x0015F040) as Quest
    BaseQuestsB[65] = Game.GetForm(0x00160409) as Quest
    BaseQuestsB[66] = Game.GetForm(0x00161D1D) as Quest
    BaseQuestsB[67] = Game.GetForm(0x00162F44) as Quest
    BaseQuestsB[68] = Game.GetForm(0x00164167) as Quest
    BaseQuestsB[69] = Game.GetForm(0x0016454E) as Quest
    BaseQuestsB[70] = Game.GetForm(0x001666C5) as Quest
    BaseQuestsB[71] = Game.GetForm(0x0016D036) as Quest
    BaseQuestsB[72] = Game.GetForm(0x00173ED9) as Quest
    BaseQuestsB[73] = Game.GetForm(0x001764DF) as Quest
    BaseQuestsB[74] = Game.GetForm(0x0017D18C) as Quest
    BaseQuestsB[75] = Game.GetForm(0x0018127D) as Quest
    BaseQuestsB[76] = Game.GetForm(0x00181280) as Quest
    BaseQuestsB[77] = Game.GetForm(0x001826BF) as Quest
    BaseQuestsB[78] = Game.GetForm(0x00182EAE) as Quest
    BaseQuestsB[79] = Game.GetForm(0x001845F7) as Quest
    BaseQuestsB[80] = Game.GetForm(0x00186642) as Quest
    BaseQuestsB[81] = Game.GetForm(0x00186A08) as Quest
    BaseQuestsB[82] = Game.GetForm(0x00186C79) as Quest
    BaseQuestsB[83] = Game.GetForm(0x0019E746) as Quest
    BaseQuestsB[84] = Game.GetForm(0x001A001C) as Quest
    BaseQuestsB[85] = Game.GetForm(0x002269A9) as Quest
    BaseQuestsB[86] = Game.GetForm(0x002407D0) as Quest
    BaseQuestsB[87] = Game.GetForm(0x0024A38D) as Quest
    DLCQuests = new Quest[86]
    DLCQuestPluginCode = new int[86]
    DLCQuestLocalFID = new int[86]
    if Game.IsPluginInstalled("DLCRobot.esm")
        DLCQuests[0] = Game.GetFormFromFile(0x000801, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[0] = 1
        DLCQuestLocalFID[0] = 2049
        DLCQuests[1] = Game.GetFormFromFile(0x000802, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[1] = 1
        DLCQuestLocalFID[1] = 2050
        DLCQuests[2] = Game.GetFormFromFile(0x000806, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[2] = 1
        DLCQuestLocalFID[2] = 2054
        DLCQuests[3] = Game.GetFormFromFile(0x0010F5, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[3] = 1
        DLCQuestLocalFID[3] = 4341
        DLCQuests[4] = Game.GetFormFromFile(0x002833, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[4] = 1
        DLCQuestLocalFID[4] = 10291
        DLCQuests[5] = Game.GetFormFromFile(0x003E8A, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[5] = 1
        DLCQuestLocalFID[5] = 16010
        DLCQuests[6] = Game.GetFormFromFile(0x003E8F, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[6] = 1
        DLCQuestLocalFID[6] = 16015
        DLCQuests[7] = Game.GetFormFromFile(0x003E90, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[7] = 1
        DLCQuestLocalFID[7] = 16016
        DLCQuests[8] = Game.GetFormFromFile(0x008508, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[8] = 1
        DLCQuestLocalFID[8] = 34056
        DLCQuests[9] = Game.GetFormFromFile(0x00AF4C, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[9] = 1
        DLCQuestLocalFID[9] = 44876
        DLCQuests[10] = Game.GetFormFromFile(0x00AF4D, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[10] = 1
        DLCQuestLocalFID[10] = 44877
        DLCQuests[11] = Game.GetFormFromFile(0x00AF50, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[11] = 1
        DLCQuestLocalFID[11] = 44880
        DLCQuests[12] = Game.GetFormFromFile(0x00AF51, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[12] = 1
        DLCQuestLocalFID[12] = 44881
        DLCQuests[13] = Game.GetFormFromFile(0x00D5FC, "DLCRobot.esm") as Quest
        DLCQuestPluginCode[13] = 1
        DLCQuestLocalFID[13] = 54780
    endif
    if Game.IsPluginInstalled("DLCCoast.esm")
        DLCQuests[14] = Game.GetFormFromFile(0x001B3F, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[14] = 3
        DLCQuestLocalFID[14] = 6975
        DLCQuests[15] = Game.GetFormFromFile(0x001B40, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[15] = 3
        DLCQuestLocalFID[15] = 6976
        DLCQuests[16] = Game.GetFormFromFile(0x001B41, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[16] = 3
        DLCQuestLocalFID[16] = 6977
        DLCQuests[17] = Game.GetFormFromFile(0x001B42, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[17] = 3
        DLCQuestLocalFID[17] = 6978
        DLCQuests[18] = Game.GetFormFromFile(0x001B43, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[18] = 3
        DLCQuestLocalFID[18] = 6979
        DLCQuests[19] = Game.GetFormFromFile(0x001B44, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[19] = 3
        DLCQuestLocalFID[19] = 6980
        DLCQuests[20] = Game.GetFormFromFile(0x004F2C, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[20] = 3
        DLCQuestLocalFID[20] = 20268
        DLCQuests[21] = Game.GetFormFromFile(0x00A990, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[21] = 3
        DLCQuestLocalFID[21] = 43408
        DLCQuests[22] = Game.GetFormFromFile(0x00A991, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[22] = 3
        DLCQuestLocalFID[22] = 43409
        DLCQuests[23] = Game.GetFormFromFile(0x00A992, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[23] = 3
        DLCQuestLocalFID[23] = 43410
        DLCQuests[24] = Game.GetFormFromFile(0x00AEC3, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[24] = 3
        DLCQuestLocalFID[24] = 44739
        DLCQuests[25] = Game.GetFormFromFile(0x00AEC4, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[25] = 3
        DLCQuestLocalFID[25] = 44740
        DLCQuests[26] = Game.GetFormFromFile(0x00AFB1, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[26] = 3
        DLCQuestLocalFID[26] = 44977
        DLCQuests[27] = Game.GetFormFromFile(0x00EB4C, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[27] = 3
        DLCQuestLocalFID[27] = 60236
        DLCQuests[28] = Game.GetFormFromFile(0x00EB51, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[28] = 3
        DLCQuestLocalFID[28] = 60241
        DLCQuests[29] = Game.GetFormFromFile(0x01055C, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[29] = 3
        DLCQuestLocalFID[29] = 66908
        DLCQuests[30] = Game.GetFormFromFile(0x013F38, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[30] = 3
        DLCQuestLocalFID[30] = 81720
        DLCQuests[31] = Game.GetFormFromFile(0x013F39, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[31] = 3
        DLCQuestLocalFID[31] = 81721
        DLCQuests[32] = Game.GetFormFromFile(0x013F3A, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[32] = 3
        DLCQuestLocalFID[32] = 81722
        DLCQuests[33] = Game.GetFormFromFile(0x01536F, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[33] = 3
        DLCQuestLocalFID[33] = 86895
        DLCQuests[34] = Game.GetFormFromFile(0x01B0AF, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[34] = 3
        DLCQuestLocalFID[34] = 110767
        DLCQuests[35] = Game.GetFormFromFile(0x02039A, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[35] = 3
        DLCQuestLocalFID[35] = 131994
        DLCQuests[36] = Game.GetFormFromFile(0x02127F, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[36] = 3
        DLCQuestLocalFID[36] = 135807
        DLCQuests[37] = Game.GetFormFromFile(0x02399F, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[37] = 3
        DLCQuestLocalFID[37] = 145823
        DLCQuests[38] = Game.GetFormFromFile(0x023ACA, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[38] = 3
        DLCQuestLocalFID[38] = 146122
        DLCQuests[39] = Game.GetFormFromFile(0x023ACB, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[39] = 3
        DLCQuestLocalFID[39] = 146123
        DLCQuests[40] = Game.GetFormFromFile(0x02B500, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[40] = 3
        DLCQuestLocalFID[40] = 177408
        DLCQuests[41] = Game.GetFormFromFile(0x02C8B3, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[41] = 3
        DLCQuestLocalFID[41] = 182451
        DLCQuests[42] = Game.GetFormFromFile(0x036763, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[42] = 3
        DLCQuestLocalFID[42] = 223075
        DLCQuests[43] = Game.GetFormFromFile(0x039953, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[43] = 3
        DLCQuestLocalFID[43] = 235859
        DLCQuests[44] = Game.GetFormFromFile(0x04049B, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[44] = 3
        DLCQuestLocalFID[44] = 263323
        DLCQuests[45] = Game.GetFormFromFile(0x040A86, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[45] = 3
        DLCQuestLocalFID[45] = 264838
        DLCQuests[46] = Game.GetFormFromFile(0x040A87, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[46] = 3
        DLCQuestLocalFID[46] = 264839
        DLCQuests[47] = Game.GetFormFromFile(0x0423AA, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[47] = 3
        DLCQuestLocalFID[47] = 271274
        DLCQuests[48] = Game.GetFormFromFile(0x0456D3, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[48] = 3
        DLCQuestLocalFID[48] = 284371
        DLCQuests[49] = Game.GetFormFromFile(0x04B129, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[49] = 3
        DLCQuestLocalFID[49] = 307497
        DLCQuests[50] = Game.GetFormFromFile(0x04B1F6, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[50] = 3
        DLCQuestLocalFID[50] = 307702
        DLCQuests[51] = Game.GetFormFromFile(0x04B95A, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[51] = 3
        DLCQuestLocalFID[51] = 309594
        DLCQuests[52] = Game.GetFormFromFile(0x04E779, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[52] = 3
        DLCQuestLocalFID[52] = 321401
        DLCQuests[53] = Game.GetFormFromFile(0x04E77A, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[53] = 3
        DLCQuestLocalFID[53] = 321402
        DLCQuests[54] = Game.GetFormFromFile(0x0500E4, "DLCCoast.esm") as Quest
        DLCQuestPluginCode[54] = 3
        DLCQuestLocalFID[54] = 327908
    endif
    if Game.IsPluginInstalled("DLCNukaWorld.esm")
        DLCQuests[55] = Game.GetFormFromFile(0x000800, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[55] = 4
        DLCQuestLocalFID[55] = 2048
        DLCQuests[56] = Game.GetFormFromFile(0x000801, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[56] = 4
        DLCQuestLocalFID[56] = 2049
        DLCQuests[57] = Game.GetFormFromFile(0x000802, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[57] = 4
        DLCQuestLocalFID[57] = 2050
        DLCQuests[58] = Game.GetFormFromFile(0x000803, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[58] = 4
        DLCQuestLocalFID[58] = 2051
        DLCQuests[59] = Game.GetFormFromFile(0x000804, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[59] = 4
        DLCQuestLocalFID[59] = 2052
        DLCQuests[60] = Game.GetFormFromFile(0x000805, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[60] = 4
        DLCQuestLocalFID[60] = 2053
        DLCQuests[61] = Game.GetFormFromFile(0x000806, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[61] = 4
        DLCQuestLocalFID[61] = 2054
        DLCQuests[62] = Game.GetFormFromFile(0x000807, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[62] = 4
        DLCQuestLocalFID[62] = 2055
        DLCQuests[63] = Game.GetFormFromFile(0x00DB37, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[63] = 4
        DLCQuestLocalFID[63] = 56119
        DLCQuests[64] = Game.GetFormFromFile(0x014352, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[64] = 4
        DLCQuestLocalFID[64] = 82770
        DLCQuests[65] = Game.GetFormFromFile(0x016E18, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[65] = 4
        DLCQuestLocalFID[65] = 93720
        DLCQuests[66] = Game.GetFormFromFile(0x017F46, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[66] = 4
        DLCQuestLocalFID[66] = 98118
        DLCQuests[67] = Game.GetFormFromFile(0x019088, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[67] = 4
        DLCQuestLocalFID[67] = 102536
        DLCQuests[68] = Game.GetFormFromFile(0x01B170, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[68] = 4
        DLCQuestLocalFID[68] = 110960
        DLCQuests[69] = Game.GetFormFromFile(0x01E34A, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[69] = 4
        DLCQuestLocalFID[69] = 123722
        DLCQuests[70] = Game.GetFormFromFile(0x02191C, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[70] = 4
        DLCQuestLocalFID[70] = 137500
        DLCQuests[71] = Game.GetFormFromFile(0x0260E2, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[71] = 4
        DLCQuestLocalFID[71] = 155874
        DLCQuests[72] = Game.GetFormFromFile(0x027704, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[72] = 4
        DLCQuestLocalFID[72] = 161540
        DLCQuests[73] = Game.GetFormFromFile(0x0322DA, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[73] = 4
        DLCQuestLocalFID[73] = 205530
        DLCQuests[74] = Game.GetFormFromFile(0x032A4A, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[74] = 4
        DLCQuestLocalFID[74] = 207434
        DLCQuests[75] = Game.GetFormFromFile(0x032A66, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[75] = 4
        DLCQuestLocalFID[75] = 207462
        DLCQuests[76] = Game.GetFormFromFile(0x03684E, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[76] = 4
        DLCQuestLocalFID[76] = 223310
        DLCQuests[77] = Game.GetFormFromFile(0x03684F, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[77] = 4
        DLCQuestLocalFID[77] = 223311
        DLCQuests[78] = Game.GetFormFromFile(0x039262, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[78] = 4
        DLCQuestLocalFID[78] = 234082
        DLCQuests[79] = Game.GetFormFromFile(0x03AC61, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[79] = 4
        DLCQuestLocalFID[79] = 240737
        DLCQuests[80] = Game.GetFormFromFile(0x03C5A7, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[80] = 4
        DLCQuestLocalFID[80] = 247207
        DLCQuests[81] = Game.GetFormFromFile(0x0431AB, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[81] = 4
        DLCQuestLocalFID[81] = 274859
        DLCQuests[82] = Game.GetFormFromFile(0x044993, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[82] = 4
        DLCQuestLocalFID[82] = 280979
        DLCQuests[83] = Game.GetFormFromFile(0x04990A, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[83] = 4
        DLCQuestLocalFID[83] = 301322
        DLCQuests[84] = Game.GetFormFromFile(0x04BD3C, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[84] = 4
        DLCQuestLocalFID[84] = 310588
        DLCQuests[85] = Game.GetFormFromFile(0x051012, "DLCNukaWorld.esm") as Quest
        DLCQuestPluginCode[85] = 4
        DLCQuestLocalFID[85] = 331794
    endif
    ObjCheckIDsA = new int[105]
    ObjCheckIDsA[0] = 0
    ObjCheckIDsA[1] = 1
    ObjCheckIDsA[2] = 2
    ObjCheckIDsA[3] = 3
    ObjCheckIDsA[4] = 4
    ObjCheckIDsA[5] = 5
    ObjCheckIDsA[6] = 6
    ObjCheckIDsA[7] = 7
    ObjCheckIDsA[8] = 8
    ObjCheckIDsA[9] = 9
    ObjCheckIDsA[10] = 10
    ObjCheckIDsA[11] = 11
    ObjCheckIDsA[12] = 12
    ObjCheckIDsA[13] = 13
    ObjCheckIDsA[14] = 14
    ObjCheckIDsA[15] = 15
    ObjCheckIDsA[16] = 16
    ObjCheckIDsA[17] = 17
    ObjCheckIDsA[18] = 20
    ObjCheckIDsA[19] = 21
    ObjCheckIDsA[20] = 22
    ObjCheckIDsA[21] = 25
    ObjCheckIDsA[22] = 26
    ObjCheckIDsA[23] = 27
    ObjCheckIDsA[24] = 29
    ObjCheckIDsA[25] = 30
    ObjCheckIDsA[26] = 31
    ObjCheckIDsA[27] = 32
    ObjCheckIDsA[28] = 33
    ObjCheckIDsA[29] = 34
    ObjCheckIDsA[30] = 35
    ObjCheckIDsA[31] = 36
    ObjCheckIDsA[32] = 40
    ObjCheckIDsA[33] = 44
    ObjCheckIDsA[34] = 45
    ObjCheckIDsA[35] = 46
    ObjCheckIDsA[36] = 50
    ObjCheckIDsA[37] = 51
    ObjCheckIDsA[38] = 55
    ObjCheckIDsA[39] = 56
    ObjCheckIDsA[40] = 58
    ObjCheckIDsA[41] = 60
    ObjCheckIDsA[42] = 62
    ObjCheckIDsA[43] = 64
    ObjCheckIDsA[44] = 65
    ObjCheckIDsA[45] = 66
    ObjCheckIDsA[46] = 70
    ObjCheckIDsA[47] = 71
    ObjCheckIDsA[48] = 72
    ObjCheckIDsA[49] = 74
    ObjCheckIDsA[50] = 75
    ObjCheckIDsA[51] = 76
    ObjCheckIDsA[52] = 80
    ObjCheckIDsA[53] = 81
    ObjCheckIDsA[54] = 82
    ObjCheckIDsA[55] = 84
    ObjCheckIDsA[56] = 85
    ObjCheckIDsA[57] = 86
    ObjCheckIDsA[58] = 87
    ObjCheckIDsA[59] = 90
    ObjCheckIDsA[60] = 95
    ObjCheckIDsA[61] = 96
    ObjCheckIDsA[62] = 100
    ObjCheckIDsA[63] = 101
    ObjCheckIDsA[64] = 102
    ObjCheckIDsA[65] = 103
    ObjCheckIDsA[66] = 104
    ObjCheckIDsA[67] = 105
    ObjCheckIDsA[68] = 106
    ObjCheckIDsA[69] = 108
    ObjCheckIDsA[70] = 110
    ObjCheckIDsA[71] = 111
    ObjCheckIDsA[72] = 112
    ObjCheckIDsA[73] = 113
    ObjCheckIDsA[74] = 114
    ObjCheckIDsA[75] = 115
    ObjCheckIDsA[76] = 116
    ObjCheckIDsA[77] = 117
    ObjCheckIDsA[78] = 118
    ObjCheckIDsA[79] = 120
    ObjCheckIDsA[80] = 121
    ObjCheckIDsA[81] = 125
    ObjCheckIDsA[82] = 130
    ObjCheckIDsA[83] = 131
    ObjCheckIDsA[84] = 140
    ObjCheckIDsA[85] = 141
    ObjCheckIDsA[86] = 148
    ObjCheckIDsA[87] = 150
    ObjCheckIDsA[88] = 151
    ObjCheckIDsA[89] = 152
    ObjCheckIDsA[90] = 155
    ObjCheckIDsA[91] = 157
    ObjCheckIDsA[92] = 158
    ObjCheckIDsA[93] = 160
    ObjCheckIDsA[94] = 165
    ObjCheckIDsA[95] = 170
    ObjCheckIDsA[96] = 173
    ObjCheckIDsA[97] = 175
    ObjCheckIDsA[98] = 178
    ObjCheckIDsA[99] = 180
    ObjCheckIDsA[100] = 190
    ObjCheckIDsA[101] = 195
    ObjCheckIDsA[102] = 200
    ObjCheckIDsA[103] = 201
    ObjCheckIDsA[104] = 205
    ObjCheckIDsB = new int[99]
    ObjCheckIDsB[0] = 210
    ObjCheckIDsB[1] = 217
    ObjCheckIDsB[2] = 220
    ObjCheckIDsB[3] = 230
    ObjCheckIDsB[4] = 240
    ObjCheckIDsB[5] = 245
    ObjCheckIDsB[6] = 250
    ObjCheckIDsB[7] = 251
    ObjCheckIDsB[8] = 252
    ObjCheckIDsB[9] = 260
    ObjCheckIDsB[10] = 270
    ObjCheckIDsB[11] = 290
    ObjCheckIDsB[12] = 300
    ObjCheckIDsB[13] = 305
    ObjCheckIDsB[14] = 310
    ObjCheckIDsB[15] = 320
    ObjCheckIDsB[16] = 325
    ObjCheckIDsB[17] = 330
    ObjCheckIDsB[18] = 350
    ObjCheckIDsB[19] = 360
    ObjCheckIDsB[20] = 375
    ObjCheckIDsB[21] = 380
    ObjCheckIDsB[22] = 390
    ObjCheckIDsB[23] = 400
    ObjCheckIDsB[24] = 401
    ObjCheckIDsB[25] = 402
    ObjCheckIDsB[26] = 405
    ObjCheckIDsB[27] = 407
    ObjCheckIDsB[28] = 410
    ObjCheckIDsB[29] = 420
    ObjCheckIDsB[30] = 425
    ObjCheckIDsB[31] = 430
    ObjCheckIDsB[32] = 440
    ObjCheckIDsB[33] = 442
    ObjCheckIDsB[34] = 445
    ObjCheckIDsB[35] = 450
    ObjCheckIDsB[36] = 460
    ObjCheckIDsB[37] = 470
    ObjCheckIDsB[38] = 475
    ObjCheckIDsB[39] = 490
    ObjCheckIDsB[40] = 500
    ObjCheckIDsB[41] = 510
    ObjCheckIDsB[42] = 540
    ObjCheckIDsB[43] = 550
    ObjCheckIDsB[44] = 590
    ObjCheckIDsB[45] = 598
    ObjCheckIDsB[46] = 599
    ObjCheckIDsB[47] = 600
    ObjCheckIDsB[48] = 610
    ObjCheckIDsB[49] = 640
    ObjCheckIDsB[50] = 650
    ObjCheckIDsB[51] = 700
    ObjCheckIDsB[52] = 710
    ObjCheckIDsB[53] = 720
    ObjCheckIDsB[54] = 725
    ObjCheckIDsB[55] = 730
    ObjCheckIDsB[56] = 735
    ObjCheckIDsB[57] = 740
    ObjCheckIDsB[58] = 750
    ObjCheckIDsB[59] = 775
    ObjCheckIDsB[60] = 800
    ObjCheckIDsB[61] = 805
    ObjCheckIDsB[62] = 810
    ObjCheckIDsB[63] = 850
    ObjCheckIDsB[64] = 900
    ObjCheckIDsB[65] = 905
    ObjCheckIDsB[66] = 910
    ObjCheckIDsB[67] = 915
    ObjCheckIDsB[68] = 925
    ObjCheckIDsB[69] = 950
    ObjCheckIDsB[70] = 1000
    ObjCheckIDsB[71] = 1050
    ObjCheckIDsB[72] = 1100
    ObjCheckIDsB[73] = 1150
    ObjCheckIDsB[74] = 1190
    ObjCheckIDsB[75] = 1200
    ObjCheckIDsB[76] = 1210
    ObjCheckIDsB[77] = 1250
    ObjCheckIDsB[78] = 1300
    ObjCheckIDsB[79] = 1350
    ObjCheckIDsB[80] = 1360
    ObjCheckIDsB[81] = 1400
    ObjCheckIDsB[82] = 1450
    ObjCheckIDsB[83] = 2000
    ObjCheckIDsB[84] = 2100
    ObjCheckIDsB[85] = 2200
    ObjCheckIDsB[86] = 2300
    ObjCheckIDsB[87] = 2400
    ObjCheckIDsB[88] = 2500
    ObjCheckIDsB[89] = 2600
    ObjCheckIDsB[90] = 2800
    ObjCheckIDsB[91] = 2900
    ObjCheckIDsB[92] = 3000
    ObjCheckIDsB[93] = 4000
    ObjCheckIDsB[94] = 5000
    ObjCheckIDsB[95] = 6000
    ObjCheckIDsB[96] = 7000
    ObjCheckIDsB[97] = 8000
    ObjCheckIDsB[98] = 9000
    DynamicModQuests = new Quest[32]
    CachedActiveQuests = new Quest[8]
    CachedActiveStages = new int[8]
    CachedActiveObjSigs = new int[8]
    CachedActiveFlags = new bool[8]
    CachedActiveJson = new string[8]
    CachedActiveBuiltRT = new float[8]
    bQuestArraysReady = true
EndFunction

Function EnsureQuestArrays()
    if !bQuestArraysReady || BaseQuestsA == None || BaseQuestsA.Length == 0 || ObjCheckIDsA == None || DynamicModQuests == None || CachedActiveQuests == None || CachedActiveQuests.Length == 0 || CachedActiveFlags == None || CachedActiveFlags.Length == 0
        InitQuestArrays()
    endif
EndFunction

Function RegisterDynamicQuestFromActor(Actor akAct)
    if akAct == None
        return
    endif
    Package kPkg = akAct.GetCurrentPackage()
    if kPkg == None
        return
    endif
    Quest kQ = kPkg.GetOwningQuest()
    if kQ == None
        return
    endif
    int iQFID = kQ.GetFormID()
    ; Non-0x00 plugins (DLCs, Sim Settlements 2, Heather Casdin, Companion Ivy, ESLs, etc.)
    if iQFID >= 0 && iQFID < 16777216
        return
    endif
    if !kQ.IsRunning() || kQ.IsCompleted()
        return
    endif
    EnsureQuestArrays()
    int iIdx = 0
    while iIdx < DynamicModQuests.Length
        if DynamicModQuests[iIdx] == kQ
            return
        endif
        iIdx += 1
    endWhile
    int iSlot = 0
    while iSlot < DynamicModQuests.Length
        Quest kExisting = DynamicModQuests[iSlot]
        if kExisting == None || (!kExisting.IsRunning() && !kExisting.IsCompleted()) || (kExisting.IsCompleted() && IsCompletedQuestReported(kExisting.GetFormID()))
            DynamicModQuests[iSlot] = kQ
            return
        endif
        iSlot += 1
    endWhile
EndFunction

string Function BuildQuestEntryJson(Quest akQ, int aiPluginCode, int aiEmitFID, bool abActive)
    int iStage = akQ.GetCurrentStageID()
    string sObjs = ""
    int iObjCount = 0
    int iSig = 0

    if ObjCheckIDsA != None
        int iA = 0
        while iA < ObjCheckIDsA.Length && iObjCount < 6
            int iOID = ObjCheckIDsA[iA]
            if akQ.HasObjective(iOID) && akQ.IsObjectiveDisplayed(iOID) && !akQ.IsObjectiveCompleted(iOID)
                if sObjs != ""
                    sObjs = sObjs + "," + iOID
                else
                    sObjs = "" + iOID
                endif
                iSig = iSig * 31 + iOID + 7
                iObjCount += 1
            endif
            iA += 1
        endWhile
    endif

    if ObjCheckIDsB != None && iObjCount < 6
        int iB = 0
        while iB < ObjCheckIDsB.Length && iObjCount < 6
            int iOIDB = ObjCheckIDsB[iB]
            if akQ.HasObjective(iOIDB) && akQ.IsObjectiveDisplayed(iOIDB) && !akQ.IsObjectiveCompleted(iOIDB)
                if sObjs != ""
                    sObjs = sObjs + "," + iOIDB
                else
                    sObjs = "" + iOIDB
                endif
                iSig = iSig * 31 + iOIDB + 7
                iObjCount += 1
            endif
            iB += 1
        endWhile
    endif

    iLastBuiltObjSig = iSig

    string sAlocs = ""
    int iAl = 0
    int iFoundLocAliases = 0
    while iAl <= 28 && iFoundLocAliases < 5
        LocationAlias kLA = akQ.GetAlias(iAl) as LocationAlias
        if kLA != None
            Location kALoc = kLA.GetLocation()
            if kALoc != None
                int iLF = kALoc.GetFormID()
                if iLF != 0
                    string sPair = "\"" + iAl + "\":" + iLF
                    if sAlocs != ""
                        sAlocs = sAlocs + "," + sPair
                    else
                        sAlocs = sPair
                    endif
                    iFoundLocAliases += 1
                endif
            endif
        endif
        iAl += 1
    endWhile

    return "{\"p\":" + aiPluginCode + ",\"fid\":" + aiEmitFID + ",\"act\":" + BoolToJson(abActive) + ",\"st\":" + iStage + ",\"objs\":[" + sObjs + "],\"alocs\":{" + sAlocs + "}}"
EndFunction

Function EnsureCompletedQuestArrays()
    if ObservedRunningQuests == None || ObservedRunningQuests.Length == 0 || ObservedRunningPCodes == None || ObservedRunningEmitFIDs == None
        ObservedRunningQuests = new Quest[24]
        ObservedRunningPCodes = new int[24]
        ObservedRunningEmitFIDs = new int[24]
    endif
    if ReportedCompletedFidsA == None || ReportedCompletedFidsA.Length == 0 || ReportedCompletedFidsB == None || ReportedCompletedFidsB.Length == 0
        ReportedCompletedFidsA = new int[128]
        ReportedCompletedFidsB = new int[128]
        iReportedCompletedCountA = 0
        iReportedCompletedCountB = 0
    endif
EndFunction

bool Function IsCompletedQuestReported(int aiFullFID)
    if aiFullFID == 0
        return true
    endif
    EnsureCompletedQuestArrays()
    if ReportedCompletedFidsA.Find(aiFullFID) >= 0
        return true
    endif
    if ReportedCompletedFidsB.Find(aiFullFID) >= 0
        return true
    endif
    return false
EndFunction

Function MarkCompletedQuestReported(int aiFullFID)
    if aiFullFID == 0
        return
    endif
    EnsureCompletedQuestArrays()
    if ReportedCompletedFidsA.Find(aiFullFID) >= 0 || ReportedCompletedFidsB.Find(aiFullFID) >= 0
        return
    endif
    if iReportedCompletedCountA < 128
        ReportedCompletedFidsA[iReportedCompletedCountA] = aiFullFID
        iReportedCompletedCountA += 1
    elseif iReportedCompletedCountB < 128
        ReportedCompletedFidsB[iReportedCompletedCountB] = aiFullFID
        iReportedCompletedCountB += 1
    endif
EndFunction

Function RememberObservedRunningQuest(Quest akQ, int aiPluginCode, int aiEmitFID)
    if akQ == None || akQ.IsCompleted()
        return
    endif
    EnsureCompletedQuestArrays()
    int iFree = -1
    int iIdx = 0
    while iIdx < ObservedRunningQuests.Length
        Quest kSlot = ObservedRunningQuests[iIdx]
        if kSlot == akQ
            ObservedRunningPCodes[iIdx] = aiPluginCode
            ObservedRunningEmitFIDs[iIdx] = aiEmitFID
            return
        elseif (kSlot == None || kSlot.IsCompleted()) && iFree < 0
            iFree = iIdx
        endif
        iIdx += 1
    endWhile
    if iFree >= 0
        ObservedRunningQuests[iFree] = akQ
        ObservedRunningPCodes[iFree] = aiPluginCode
        ObservedRunningEmitFIDs[iFree] = aiEmitFID
    endif
EndFunction

Function EmitCompletedQuestEvent(Quest akQ, int aiPluginCode, int aiEmitFID, bool abBaseline, Actor akPlayer)
    if akQ == None
        return
    endif
    int iStage = akQ.GetCurrentStageID()
    int iLocF = 0
    if akPlayer != None
        Location kCL = akPlayer.GetCurrentLocation()
        if kCL != None
            iLocF = kCL.GetFormID()
        endif
    endif
    int iDayNow = Utility.GetCurrentGameTime() as int
    string sPayload = "{\"p\":" + aiPluginCode + ",\"fid\":" + aiEmitFID + ",\"st\":" + iStage + ",\"loc_fid\":" + iLocF + ",\"day\":" + iDayNow + ",\"baseline\":" + BoolToJson(abBaseline) + "}"
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_QUEST_COMPLETED] " + sPayload)
EndFunction

Function SeedCompletedQuestsBaseline(Actor akPlayer)
    EnsureQuestArrays()
    EnsureCompletedQuestArrays()
    Actor kPSeed = akPlayer
    Actor kPiperSeed = GetPiperActor()
    int iEmitted = 0

    int iM = 0
    while iM < DynamicModQuests.Length
        Quest kQM = DynamicModQuests[iM]
        if kQM != None && kQM.IsCompleted()
            int iFullM = kQM.GetFormID()
            if !IsCompletedQuestReported(iFullM)
                MarkCompletedQuestReported(iFullM)
                if iEmitted < 20
                    EmitCompletedQuestEvent(kQM, 99, iFullM, true, kPSeed)
                    iEmitted += 1
                endif
            endif
        endif
        iM += 1
    endWhile

    int iA = 0
    while iA < BaseQuestsA.Length
        if iA > 0 && (iA % 25) == 0
            CooperativeLipPoll(kPSeed, kPiperSeed)
        endif
        Quest kQA = BaseQuestsA[iA]
        if kQA != None && kQA.IsCompleted()
            int iFullA = kQA.GetFormID()
            if !IsCompletedQuestReported(iFullA)
                MarkCompletedQuestReported(iFullA)
                if iEmitted < 20
                    EmitCompletedQuestEvent(kQA, 0, iFullA, true, kPSeed)
                    iEmitted += 1
                endif
            endif
        endif
        iA += 1
    endWhile

    int iB = 0
    while iB < BaseQuestsB.Length
        if iB > 0 && (iB % 25) == 0
            CooperativeLipPoll(kPSeed, kPiperSeed)
        endif
        Quest kQB = BaseQuestsB[iB]
        if kQB != None && kQB.IsCompleted()
            int iFullB = kQB.GetFormID()
            if !IsCompletedQuestReported(iFullB)
                MarkCompletedQuestReported(iFullB)
                if iEmitted < 20
                    EmitCompletedQuestEvent(kQB, 0, iFullB, true, kPSeed)
                    iEmitted += 1
                endif
            endif
        endif
        iB += 1
    endWhile

    int iD = 0
    while iD < DLCQuests.Length
        if iD > 0 && (iD % 25) == 0
            CooperativeLipPoll(kPSeed, kPiperSeed)
        endif
        Quest kQD = DLCQuests[iD]
        if kQD != None && kQD.IsCompleted()
            int iFullD = kQD.GetFormID()
            if !IsCompletedQuestReported(iFullD)
                MarkCompletedQuestReported(iFullD)
                if iEmitted < 20
                    EmitCompletedQuestEvent(kQD, DLCQuestPluginCode[iD], DLCQuestLocalFID[iD], true, kPSeed)
                    iEmitted += 1
                endif
            endif
        endif
        iD += 1
    endWhile

    iLastQuestsCompletedStat = Game.QueryStat("Quests Completed")
    bCompletedBaselineReady = true
EndFunction

bool Function HasPendingCompletedQuestFast()
    int iQCFast = Game.QueryStat("Quests Completed")
    if iLastQuestsCompletedStat >= 0 && iQCFast > iLastQuestsCompletedStat
        return true
    endif
    if ObservedRunningQuests != None
        int iFO = 0
        while iFO < ObservedRunningQuests.Length
            Quest kFO = ObservedRunningQuests[iFO]
            if kFO != None && kFO.IsCompleted()
                return true
            endif
            iFO += 1
        endWhile
    endif
    return false
EndFunction

Function CheckNewlyCompletedQuests(Actor akPlayer)
    EnsureCompletedQuestArrays()
    int iNewEmitted = 0
    int iObs = 0
    while iObs < ObservedRunningQuests.Length
        Quest kOQ = ObservedRunningQuests[iObs]
        if kOQ != None && kOQ.IsCompleted()
            int iFullO = kOQ.GetFormID()
            if !IsCompletedQuestReported(iFullO)
                MarkCompletedQuestReported(iFullO)
                EmitCompletedQuestEvent(kOQ, ObservedRunningPCodes[iObs], ObservedRunningEmitFIDs[iObs], false, akPlayer)
                iNewEmitted += 1
            endif
            ObservedRunningQuests[iObs] = None
        endif
        iObs += 1
    endWhile

    int iQCNow = Game.QueryStat("Quests Completed")
    if iLastQuestsCompletedStat >= 0 && iQCNow > iLastQuestsCompletedStat
        iLastQuestsCompletedStat = iQCNow
        Actor kPiperQC = GetPiperActor()
        int iM2 = 0
        while iM2 < DynamicModQuests.Length && iNewEmitted < 5
            Quest kQM2 = DynamicModQuests[iM2]
            if kQM2 != None && kQM2.IsCompleted()
                int iFullM2 = kQM2.GetFormID()
                if !IsCompletedQuestReported(iFullM2)
                    MarkCompletedQuestReported(iFullM2)
                    EmitCompletedQuestEvent(kQM2, 99, iFullM2, false, akPlayer)
                    iNewEmitted += 1
                endif
            endif
            iM2 += 1
        endWhile

        int iA2 = 0
        while iA2 < BaseQuestsA.Length && iNewEmitted < 5
            if iA2 > 0 && (iA2 % 25) == 0
                CooperativeLipPoll(akPlayer, kPiperQC)
            endif
            Quest kQA2 = BaseQuestsA[iA2]
            if kQA2 != None && kQA2.IsCompleted()
                int iFullA2 = kQA2.GetFormID()
                if !IsCompletedQuestReported(iFullA2)
                    MarkCompletedQuestReported(iFullA2)
                    EmitCompletedQuestEvent(kQA2, 0, iFullA2, false, akPlayer)
                    iNewEmitted += 1
                endif
            endif
            iA2 += 1
        endWhile

        int iB2 = 0
        while iB2 < BaseQuestsB.Length && iNewEmitted < 5
            if iB2 > 0 && (iB2 % 25) == 0
                CooperativeLipPoll(akPlayer, kPiperQC)
            endif
            Quest kQB2 = BaseQuestsB[iB2]
            if kQB2 != None && kQB2.IsCompleted()
                int iFullB2 = kQB2.GetFormID()
                if !IsCompletedQuestReported(iFullB2)
                    MarkCompletedQuestReported(iFullB2)
                    EmitCompletedQuestEvent(kQB2, 0, iFullB2, false, akPlayer)
                    iNewEmitted += 1
                endif
            endif
            iB2 += 1
        endWhile

        int iD2 = 0
        while iD2 < DLCQuests.Length && iNewEmitted < 5
            if iD2 > 0 && (iD2 % 25) == 0
                CooperativeLipPoll(akPlayer, kPiperQC)
            endif
            Quest kQD2 = DLCQuests[iD2]
            if kQD2 != None && kQD2.IsCompleted()
                int iFullD2 = kQD2.GetFormID()
                if !IsCompletedQuestReported(iFullD2)
                    MarkCompletedQuestReported(iFullD2)
                    EmitCompletedQuestEvent(kQD2, DLCQuestPluginCode[iD2], DLCQuestLocalFID[iD2], false, akPlayer)
                    iNewEmitted += 1
                endif
            endif
            iD2 += 1
        endWhile
    elseif iLastQuestsCompletedStat < 0
        iLastQuestsCompletedStat = iQCNow
    endif
EndFunction

string Function GetCachedOrBuildQuestJson(Quest akQ, int aiPluginCode, int aiEmitFID, bool abActive, float afNow)
    if akQ == None
        return ""
    endif
    RememberObservedRunningQuest(akQ, aiPluginCode, aiEmitFID)
    int iStageNow = akQ.GetCurrentStageID()
    int iMatch = -1
    int iFree = -1
    int iOldest = 0
    float fOldestRT = 999999999.0
    int iC = 0
    while iC < CachedActiveQuests.Length
        if CachedActiveQuests[iC] == akQ
            iMatch = iC
            if CachedActiveStages[iC] == iStageNow && CachedActiveFlags[iC] == abActive && CachedActiveJson[iC] != "" && CachedActiveBuiltRT[iC] > 0.0 && afNow >= CachedActiveBuiltRT[iC] && (afNow - CachedActiveBuiltRT[iC]) < 60.0
                iLastBuiltObjSig = CachedActiveObjSigs[iC]
                return CachedActiveJson[iC]
            endif
        elseif CachedActiveQuests[iC] == None && iFree < 0
            iFree = iC
        endif
        if CachedActiveBuiltRT[iC] < fOldestRT
            fOldestRT = CachedActiveBuiltRT[iC]
            iOldest = iC
        endif
        iC += 1
    endWhile
    string sBuilt = BuildQuestEntryJson(akQ, aiPluginCode, aiEmitFID, abActive)
    int iDst = iMatch
    if iDst < 0
        iDst = iFree
    endif
    if iDst < 0
        iDst = iOldest
    endif
    if iDst >= 0 && iDst < CachedActiveQuests.Length
        CachedActiveQuests[iDst] = akQ
        CachedActiveStages[iDst] = iStageNow
        CachedActiveObjSigs[iDst] = iLastBuiltObjSig
        CachedActiveFlags[iDst] = abActive
        CachedActiveJson[iDst] = sBuilt
        CachedActiveBuiltRT[iDst] = afNow
    endif
    return sBuilt
EndFunction

Function RefreshActiveQuestsCache()
    EnsureQuestArrays()
    float fNowQC = Utility.GetCurrentRealTime()
    if sCachedQuestsJson != "" && fLastQuestCacheRT > 0.0 && fNowQC >= fLastQuestCacheRT && (fNowQC - fLastQuestCacheRT) < 8.0
        return
    endif
    fLastQuestCacheRT = fNowQC
    Actor kQPlayer = Game.GetPlayer()
    Actor kQPiper = GetPiperActor()
    CooperativeLipPoll(kQPlayer, kQPiper)
    string sOut = ""
    int iCount = 0
    iCurFoundActiveCount = 0
    iCurTopQuestFID = 0
    iCurTopQuestStage = 0
    iCurTopObjSig = 0

    ; Pass 1A: Tracked/Highlighted Modded Quests (Sim Settlements 2, Heather, Ivy, etc.)
    int iM = 0
    while iM < DynamicModQuests.Length && iCount < 5
        Quest kMQ = DynamicModQuests[iM]
        if kMQ != None && kMQ.IsActive() && kMQ.IsRunning() && !kMQ.IsCompleted()
            int iMFID = kMQ.GetFormID()
            string sMItem = GetCachedOrBuildQuestJson(kMQ, 99, iMFID, true, fNowQC)
            if iCount == 0
                iCurTopQuestFID = iMFID
                iCurTopQuestStage = kMQ.GetCurrentStageID()
                iCurTopObjSig = iLastBuiltObjSig
                sOut = sMItem
            else
                sOut = sOut + "," + sMItem
            endif
            iCount += 1
            iCurFoundActiveCount += 1
        endif
        iM += 1
    endWhile

    ; Pass 1B: Tracked/Highlighted Base Fallout4.esm Quests
    int iQA = 0
    while iQA < BaseQuestsA.Length && iCount < 5
        if iQA > 0 && (iQA % 20) == 0
            CooperativeLipPoll(kQPlayer, kQPiper)
        endif
        Quest kQA = BaseQuestsA[iQA]
        if kQA != None && kQA.IsActive() && kQA.IsRunning() && !kQA.IsCompleted()
            int iAFID = kQA.GetFormID()
            string sAItem = GetCachedOrBuildQuestJson(kQA, 0, iAFID, true, fNowQC)
            if iCount == 0
                iCurTopQuestFID = iAFID
                iCurTopQuestStage = kQA.GetCurrentStageID()
                iCurTopObjSig = iLastBuiltObjSig
                sOut = sAItem
            else
                sOut = sOut + "," + sAItem
            endif
            iCount += 1
            iCurFoundActiveCount += 1
        endif
        iQA += 1
    endWhile

    int iQB = 0
    while iQB < BaseQuestsB.Length && iCount < 5
        if iQB > 0 && (iQB % 20) == 0
            CooperativeLipPoll(kQPlayer, kQPiper)
        endif
        Quest kQB = BaseQuestsB[iQB]
        if kQB != None && kQB.IsActive() && kQB.IsRunning() && !kQB.IsCompleted()
            int iBFID = kQB.GetFormID()
            string sBItem = GetCachedOrBuildQuestJson(kQB, 0, iBFID, true, fNowQC)
            if iCount == 0
                iCurTopQuestFID = iBFID
                iCurTopQuestStage = kQB.GetCurrentStageID()
                iCurTopObjSig = iLastBuiltObjSig
                sOut = sBItem
            else
                sOut = sOut + "," + sBItem
            endif
            iCount += 1
            iCurFoundActiveCount += 1
        endif
        iQB += 1
    endWhile

    ; Pass 1C: Tracked/Highlighted DLC Quests (Automatron, Far Harbor, Nuka-World)
    int iQD = 0
    while iQD < DLCQuests.Length && iCount < 5
        if iQD > 0 && (iQD % 20) == 0
            CooperativeLipPoll(kQPlayer, kQPiper)
        endif
        Quest kQD = DLCQuests[iQD]
        if kQD != None && kQD.IsActive() && kQD.IsRunning() && !kQD.IsCompleted()
            int iPCode = DLCQuestPluginCode[iQD]
            int iLFID = DLCQuestLocalFID[iQD]
            string sDItem = GetCachedOrBuildQuestJson(kQD, iPCode, iLFID, true, fNowQC)
            if iCount == 0
                iCurTopQuestFID = kQD.GetFormID()
                iCurTopQuestStage = kQD.GetCurrentStageID()
                iCurTopObjSig = iLastBuiltObjSig
                sOut = sDItem
            else
                sOut = sOut + "," + sDItem
            endif
            iCount += 1
            iCurFoundActiveCount += 1
        endif
        iQD += 1
    endWhile

    ; Pass 2: Running Modded Quests (e.g. SS2 / Heather / Ivy quests running even if unchecked in Pip-Boy)
    int iM2 = 0
    int iModExtra = 0
    while iM2 < DynamicModQuests.Length && iCount < 5 && iModExtra < 2
        Quest kMQ2 = DynamicModQuests[iM2]
        if kMQ2 != None && !kMQ2.IsActive() && kMQ2.IsRunning() && !kMQ2.IsCompleted() && kMQ2.GetCurrentStageID() > 0
            int iMFID2 = kMQ2.GetFormID()
            string sMItem2 = GetCachedOrBuildQuestJson(kMQ2, 99, iMFID2, false, fNowQC)
            if iCount == 0
                iCurTopQuestFID = iMFID2
                iCurTopQuestStage = kMQ2.GetCurrentStageID()
                iCurTopObjSig = iLastBuiltObjSig
                sOut = sMItem2
            else
                sOut = sOut + "," + sMItem2
            endif
            iCount += 1
            iModExtra += 1
        endif
        iM2 += 1
    endWhile

    ; Pass 3: Fallback to up to 2 running story quests if the player currently has 0 quests checked in Pip-Boy
    if iCount == 0
        int iFA = 0
        while iFA < BaseQuestsA.Length && iCount < 2
            if iFA > 0 && (iFA % 20) == 0
                CooperativeLipPoll(kQPlayer, kQPiper)
            endif
            Quest kFA = BaseQuestsA[iFA]
            if kFA != None && kFA.IsRunning() && !kFA.IsCompleted() && kFA.GetCurrentStageID() > 0
                string sFAItem = GetCachedOrBuildQuestJson(kFA, 0, kFA.GetFormID(), false, fNowQC)
                if sOut != ""
                    sOut = sOut + "," + sFAItem
                else
                    sOut = sFAItem
                endif
                iCount += 1
            endif
            iFA += 1
        endWhile
    endif

    sCachedQuestsJson = sOut
EndFunction

Function PollQuestProgression(Actor akPlayer, Actor akPiper, bool abVanillaBusy)
    if !bCompletedBaselineReady
        SeedCompletedQuestsBaseline(akPlayer)
    endif
    RefreshActiveQuestsCache()
    if iLastActiveQuestCount < 0
        iLastPrimaryQuestFID = iCurTopQuestFID
        iLastPrimaryQuestStage = iCurTopQuestStage
        iLastPrimaryObjSig = iCurTopObjSig
        iLastActiveQuestCount = iCurFoundActiveCount
        CheckNewlyCompletedQuests(akPlayer)
        return
    endif

    bool bProgressed = false
    if iCurTopQuestFID != 0 && iCurTopQuestFID == iLastPrimaryQuestFID
        if iCurTopQuestStage != iLastPrimaryQuestStage
            bProgressed = true
        elseif iCurTopObjSig != iLastPrimaryObjSig && iCurTopObjSig != 0
            bProgressed = true
        endif
    elseif iCurTopQuestFID != 0 && iCurTopQuestFID != iLastPrimaryQuestFID && iCurFoundActiveCount > iLastActiveQuestCount
        bProgressed = true
    endif

    iLastPrimaryQuestFID = iCurTopQuestFID
    iLastPrimaryQuestStage = iCurTopQuestStage
    iLastPrimaryObjSig = iCurTopObjSig
    iLastActiveQuestCount = iCurFoundActiveCount

    if bProgressed && !abVanillaBusy && akPlayer != None && !akPlayer.IsInCombat()
        float fNowQ = Utility.GetCurrentRealTime()
        if fNowQ < fLastQuestProgRT || (fNowQ - fLastQuestProgRT) >= 25.0
            fLastQuestProgRT = fNowQ
            StartTimer(1.6, iTimerQuestProg)
        endif
    endif
    CheckNewlyCompletedQuests(akPlayer)
EndFunction

bool Function IsPartyCompanionActor(Actor akActor)
    if akActor == None
        return false
    endif
    return akActor == kPartyComp1 || akActor == kPartyComp2 || akActor == kPartyComp3 || akActor == kPartyComp4
EndFunction

Function AddOrRefreshPartySlot(Actor akCandidate, Actor akPlayer, Actor akPiper)
    if akCandidate == None || akCandidate == akPlayer || akCandidate == akPiper
        return
    endif
    if akCandidate.IsDead() || akCandidate.IsDisabled() || akCandidate.IsHostileToActor(akPlayer)
        return
    endif
    if akCandidate == kPartyComp1 || akCandidate == kPartyComp2 || akCandidate == kPartyComp3 || akCandidate == kPartyComp4
        return
    endif
    int iHP = (akCandidate.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
    bool bBleed = akCandidate.IsBleedingOut()
    if kPartyComp1 == None || kPartyComp1.IsDead() || kPartyComp1.IsDisabled() || akPlayer.GetDistance(kPartyComp1) > 3200.0
        kPartyComp1 = akCandidate
        iPartyComp1HP = iHP
        bPartyComp1Bleed = bBleed
    elseif kPartyComp2 == None || kPartyComp2.IsDead() || kPartyComp2.IsDisabled() || akPlayer.GetDistance(kPartyComp2) > 3200.0
        kPartyComp2 = akCandidate
        iPartyComp2HP = iHP
        bPartyComp2Bleed = bBleed
    elseif kPartyComp3 == None || kPartyComp3.IsDead() || kPartyComp3.IsDisabled() || akPlayer.GetDistance(kPartyComp3) > 3200.0
        kPartyComp3 = akCandidate
        iPartyComp3HP = iHP
        bPartyComp3Bleed = bBleed
    elseif kPartyComp4 == None || kPartyComp4.IsDead() || kPartyComp4.IsDisabled() || akPlayer.GetDistance(kPartyComp4) > 3200.0
        kPartyComp4 = akCandidate
        iPartyComp4HP = iHP
        bPartyComp4Bleed = bBleed
    else
        return
    endif
    RegisterForRemoteEvent(akCandidate, "OnKill")
    RegisterForRemoteEvent(akCandidate, "OnEnterBleedout")
    RegisterForRemoteEvent(akCandidate, "OnItemAdded")
    RegisterForRemoteEvent(akCandidate, "OnCombatStateChanged")
EndFunction

Function AddNotableNpcSlot(Actor akNpc, Actor akPlayer, Actor akPiper)
    if akNpc == None || akNpc == akPlayer || akNpc == akPiper || IsPartyCompanionActor(akNpc)
        return
    endif
    if akNpc.IsDead() || akNpc.IsDisabled() || akNpc.IsHostileToActor(akPlayer) || !IsCompanionInSpeechRange(akNpc, akPlayer, 2200.0)
        return
    endif
    if akNpc == kNotable1 || akNpc == kNotable2 || akNpc == kNotable3 || akNpc == kNotable4 || akNpc == kNotable5
        return
    endif
    ActorBase kBase = akNpc.GetActorBase()
    if kBase == None || !kBase.IsUnique()
        return
    endif
    if kNotable1 == None
        kNotable1 = akNpc
    elseif kNotable2 == None
        kNotable2 = akNpc
    elseif kNotable3 == None
        kNotable3 = akNpc
    elseif kNotable4 == None
        kNotable4 = akNpc
    elseif kNotable5 == None
        kNotable5 = akNpc
    endif
EndFunction

bool Function CheckCandidateIsCompanion(Actor akCand, Actor akPlayer, Actor akPiper)
    if akCand == None || akCand == akPlayer || akCand == akPiper
        return false
    endif
    if akCand.IsDead() || akCand.IsDisabled() || akCand.IsHostileToActor(akPlayer)
        return false
    endif
    if akCand.IsPlayerTeammate()
        return true
    endif
    if CurrentCompFaction == None
        CurrentCompFaction = Game.GetFormFromFile(0x00023C01, "Fallout4.esm") as Faction
    endif
    if CurrentCompFaction != None && akCand.IsInFaction(CurrentCompFaction)
        return true
    endif
    return false
EndFunction

Function UnregisterPartySlotEvents(Actor akSlot)
    if akSlot == None
        return
    endif
    UnregisterForRemoteEvent(akSlot, "OnKill")
    UnregisterForRemoteEvent(akSlot, "OnEnterBleedout")
    UnregisterForRemoteEvent(akSlot, "OnItemAdded")
    UnregisterForRemoteEvent(akSlot, "OnCombatStateChanged")
EndFunction

Function PruneStalePartySlots(Actor akPlayer, Actor akPiper)
    if kPartyComp1 != None && (kPartyComp1.IsDead() || kPartyComp1.IsDisabled() || akPlayer.GetDistance(kPartyComp1) > 2800.0 || !CheckCandidateIsCompanion(kPartyComp1, akPlayer, akPiper))
        UnregisterPartySlotEvents(kPartyComp1)
        kPartyComp1 = None
    endif
    if kPartyComp2 != None && (kPartyComp2.IsDead() || kPartyComp2.IsDisabled() || akPlayer.GetDistance(kPartyComp2) > 2800.0 || !CheckCandidateIsCompanion(kPartyComp2, akPlayer, akPiper))
        UnregisterPartySlotEvents(kPartyComp2)
        kPartyComp2 = None
    endif
    if kPartyComp3 != None && (kPartyComp3.IsDead() || kPartyComp3.IsDisabled() || akPlayer.GetDistance(kPartyComp3) > 2800.0 || !CheckCandidateIsCompanion(kPartyComp3, akPlayer, akPiper))
        UnregisterPartySlotEvents(kPartyComp3)
        kPartyComp3 = None
    endif
    if kPartyComp4 != None && (kPartyComp4.IsDead() || kPartyComp4.IsDisabled() || akPlayer.GetDistance(kPartyComp4) > 2800.0 || !CheckCandidateIsCompanion(kPartyComp4, akPlayer, akPiper))
        UnregisterPartySlotEvents(kPartyComp4)
        kPartyComp4 = None
    endif
EndFunction

Function RefreshPartyCompanions(Actor akPlayer, Actor akPiper)
    if akPlayer == None
        return
    endif
    fLastPartyRefreshRT = Utility.GetCurrentRealTime()
    PruneStalePartySlots(akPlayer, akPiper)

    ; 1. Native engine follower list (catches vanilla companions, Heather Casdin, Companion Ivy, Lucy MacLean, Dogmeat, etc.)
    Actor[] kFollowers = Game.GetPlayerFollowers()
    if kFollowers != None
        int iIdx = 0
        while iIdx < kFollowers.Length
            Actor kFol = kFollowers[iIdx]
            if kFol != None && kFol != akPlayer && kFol != akPiper && akPlayer.GetDistance(kFol) <= 3000.0
                AddOrRefreshPartySlot(kFol, akPlayer, akPiper)
                if !akPlayer.IsInCombat()
                    RegisterDynamicQuestFromActor(kFol)
                endif
            endif
            iIdx += 1
        endWhile
    endif

    ; 2. Direct check for Lucy MacLean if LucyCompanionFO4.esp is installed and she is an active teammate
    if Game.IsPluginInstalled("LucyCompanionFO4.esp")
        Actor kLucy = Game.GetFormFromFile(0x000821, "LucyCompanionFO4.esp") as Actor
        if kLucy != None && kLucy.IsPlayerTeammate() && IsCompanionInSpeechRange(kLucy, akPlayer, 2400.0)
            AddOrRefreshPartySlot(kLucy, akPlayer, akPiper)
        endif
    endif

    ; 3. Throttled out-of-combat ActorTypeNPC spatial scan (every 16s): catches Jake (SS2), custom companions, & notable plot NPCs without lagging combat/looting!
    float fNowScan = Utility.GetCurrentRealTime()
    if !akPlayer.IsInCombat() && !IsSpeechWindowBusy(fNowScan) && (fLastPartySpatialScanRT <= 0.0 || fNowScan < fLastPartySpatialScanRT || (fNowScan - fLastPartySpatialScanRT) >= 16.0)
        fLastPartySpatialScanRT = fNowScan
        kNotable1 = None
        kNotable2 = None
        kNotable3 = None
        kNotable4 = None
        kNotable5 = None
        if NpcKeywordCached == None
            NpcKeywordCached = Game.GetFormFromFile(0x00013794, "Fallout4.esm") as Keyword
        endif
        if NpcKeywordCached != None
            ObjectReference[] kNearRefs = akPlayer.FindAllReferencesWithKeyword(NpcKeywordCached, 2600.0)
            if kNearRefs != None
                int iR = 0
                int iMaxR = kNearRefs.Length
                if iMaxR > 12
                    iMaxR = 12
                endif
                while iR < iMaxR
                    Actor kCand = kNearRefs[iR] as Actor
                    if kCand != None && kCand != akPlayer && kCand != akPiper && !kCand.IsDead() && !kCand.IsDisabled()
                        RegisterDynamicQuestFromActor(kCand)
                        if CheckCandidateIsCompanion(kCand, akPlayer, akPiper)
                            AddOrRefreshPartySlot(kCand, akPlayer, akPiper)
                        else
                            AddNotableNpcSlot(kCand, akPlayer, akPiper)
                        endif
                    endif
                    iR += 1
                endWhile
            endif
        endif
    endif
EndFunction

Actor Function FindNearestPartyHealer(Actor akPatient, Actor akPlayer, Actor akPiper)
    if akPatient == None
        return None
    endif
    Actor kBest = None
    float fBestD = 850.0
    if kPartyComp1 != None && kPartyComp1 != akPatient && !kPartyComp1.IsDead() && !kPartyComp1.IsBleedingOut()
        float d1 = akPatient.GetDistance(kPartyComp1)
        if d1 < fBestD
            fBestD = d1
            kBest = kPartyComp1
        endif
    endif
    if kPartyComp2 != None && kPartyComp2 != akPatient && !kPartyComp2.IsDead() && !kPartyComp2.IsBleedingOut()
        float d2 = akPatient.GetDistance(kPartyComp2)
        if d2 < fBestD
            fBestD = d2
            kBest = kPartyComp2
        endif
    endif
    if kPartyComp3 != None && kPartyComp3 != akPatient && !kPartyComp3.IsDead() && !kPartyComp3.IsBleedingOut()
        float d3 = akPatient.GetDistance(kPartyComp3)
        if d3 < fBestD
            fBestD = d3
            kBest = kPartyComp3
        endif
    endif
    if kPartyComp4 != None && kPartyComp4 != akPatient && !kPartyComp4.IsDead() && !kPartyComp4.IsBleedingOut()
        float d4 = akPatient.GetDistance(kPartyComp4)
        if d4 < fBestD
            fBestD = d4
            kBest = kPartyComp4
        endif
    endif
    return kBest
EndFunction

Function CheckPartyCompanionsHealthAndHealing(Actor akPlayer, Actor akPiper, bool abVanillaBusy)
    if akPlayer == None
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    bool bPlayerDidDirectHeal = (fLastPlayerDirectHealRT > 0.0 && fNow >= fLastPlayerDirectHealRT && (fNow - fLastPlayerDirectHealRT) < 4.5)
    bool bPlayerUsedSelfPotion = (fLastPlayerPotionUsedRT > 0.0 && fNow >= fLastPlayerPotionUsedRT && (fNow - fLastPlayerPotionUsedRT) < 5.0)

    ; Check if a companion (e.g. Heather) healed Piper during combat
    if akPiper != None && !akPiper.IsDead()
        int iCurPiperHP = (akPiper.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
        if akPiper.IsInCombat() && iLastPiperHP < 68 && (iCurPiperHP - iLastPiperHP) >= 22 && !bPlayerDidDirectHeal
            Actor kPiperHealer = FindNearestPartyHealer(akPiper, akPlayer, akPiper)
            if kPiperHealer != None && !abVanillaBusy && (fNow < fLastAllyHealRT || (fNow - fLastAllyHealRT) >= 10.0)
                ActorBase kPHB = kPiperHealer.GetActorBase()
                if kPHB != None
                    fLastAllyHealRT = fNow
                    sLastHealerRole = "ally"
                    iLastHealerFID = kPHB.GetFormID()
                    sLastHealTargetRole = "piper"
                    iLastAllyEventFID = iLastHealerFID
                    StartTimer(0.9, iTimerAllyHealed)
                endif
            endif
        endif
        iLastPiperHP = iCurPiperHP
    endif

    ; Check if a companion (e.g. Heather) healed the Player during combat without Player using a Stimpak
    int iCurPlayerHPCheck = (akPlayer.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
    if akPlayer.IsInCombat() && !Utility.IsInMenuMode() && iLastPlayerHP < 70 && (iCurPlayerHPCheck - iLastPlayerHP) >= 22 && !bPlayerUsedSelfPotion
        Actor kPlayerHealer = FindNearestPartyHealer(akPlayer, akPlayer, akPiper)
        if kPlayerHealer != None && !abVanillaBusy && (fNow < fLastAllyHealRT || (fNow - fLastAllyHealRT) >= 10.0)
            ActorBase kPLHB = kPlayerHealer.GetActorBase()
            if kPLHB != None
                fLastAllyHealRT = fNow
                sLastHealerRole = "ally"
                iLastHealerFID = kPLHB.GetFormID()
                sLastHealTargetRole = "player"
                iLastAllyEventFID = iLastHealerFID
                StartTimer(0.9, iTimerAllyHealed)
            endif
        endif
    endif

    if kPartyComp1 != None && !kPartyComp1.IsDead() && akPlayer.GetDistance(kPartyComp1) <= 2600.0
        int iHP1 = (kPartyComp1.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
        bool bBl1 = kPartyComp1.IsBleedingOut()
        ActorBase kB1 = kPartyComp1.GetActorBase()
        int iFID1 = 0
        if kB1 != None
            iFID1 = kB1.GetFormID()
        endif
        int iRFID1 = 0
        Race kR1 = kPartyComp1.GetRace()
        if kR1 != None
            iRFID1 = kR1.GetFormID()
        endif
        if (bBl1 && !bPartyComp1Bleed) || (iHP1 < 30 && (iPartyComp1HP - iHP1) >= 22)
            if !abVanillaBusy && (fNow < fLastAllyHurtRT || (fNow - fLastAllyHurtRT) >= 16.0)
                fLastAllyHurtRT = fNow
                iLastAllyEventFID = iFID1
                iLastAllyEventRaceFID = iRFID1
                StartTimer(0.8, iTimerAllyHurt)
            endif
        elseif (!bBl1 && bPartyComp1Bleed) || (iPartyComp1HP < 65 && (iHP1 - iPartyComp1HP) >= 20)
            Actor kOtherHealer1 = FindNearestPartyHealer(kPartyComp1, akPlayer, akPiper)
            if !abVanillaBusy && (fNow < fLastAllyHealRT || (fNow - fLastAllyHealRT) >= 10.0)
                if !bPlayerDidDirectHeal && kOtherHealer1 != None
                    ActorBase kOH1 = kOtherHealer1.GetActorBase()
                    if kOH1 != None
                        fLastAllyHealRT = fNow
                        sLastHealerRole = "ally"
                        iLastHealerFID = kOH1.GetFormID()
                        sLastHealTargetRole = "ally"
                        iLastAllyEventFID = iFID1
                        iLastAllyEventRaceFID = iRFID1
                        StartTimer(1.0, iTimerAllyHealed)
                    endif
                elseif akPlayer.GetDistance(kPartyComp1) <= 550.0
                    fLastAllyHealRT = fNow
                    sLastHealerRole = "player"
                    iLastHealerFID = 20
                    sLastHealTargetRole = "ally"
                    iLastAllyEventFID = iFID1
                    iLastAllyEventRaceFID = iRFID1
                    StartTimer(1.0, iTimerAllyHealed)
                endif
            endif
        endif
        iPartyComp1HP = iHP1
        bPartyComp1Bleed = bBl1
    endif

    if kPartyComp2 != None && !kPartyComp2.IsDead() && akPlayer.GetDistance(kPartyComp2) <= 2600.0
        int iHP2 = (kPartyComp2.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
        bool bBl2 = kPartyComp2.IsBleedingOut()
        ActorBase kB2 = kPartyComp2.GetActorBase()
        int iFID2 = 0
        if kB2 != None
            iFID2 = kB2.GetFormID()
        endif
        int iRFID2 = 0
        Race kR2 = kPartyComp2.GetRace()
        if kR2 != None
            iRFID2 = kR2.GetFormID()
        endif
        if (bBl2 && !bPartyComp2Bleed) || (iHP2 < 30 && (iPartyComp2HP - iHP2) >= 22)
            if !abVanillaBusy && (fNow < fLastAllyHurtRT || (fNow - fLastAllyHurtRT) >= 16.0)
                fLastAllyHurtRT = fNow
                iLastAllyEventFID = iFID2
                iLastAllyEventRaceFID = iRFID2
                StartTimer(0.8, iTimerAllyHurt)
            endif
        elseif (!bBl2 && bPartyComp2Bleed) || (iPartyComp2HP < 65 && (iHP2 - iPartyComp2HP) >= 20)
            Actor kOtherHealer2 = FindNearestPartyHealer(kPartyComp2, akPlayer, akPiper)
            if !abVanillaBusy && (fNow < fLastAllyHealRT || (fNow - fLastAllyHealRT) >= 10.0)
                if !bPlayerDidDirectHeal && kOtherHealer2 != None
                    ActorBase kOH2 = kOtherHealer2.GetActorBase()
                    if kOH2 != None
                        fLastAllyHealRT = fNow
                        sLastHealerRole = "ally"
                        iLastHealerFID = kOH2.GetFormID()
                        sLastHealTargetRole = "ally"
                        iLastAllyEventFID = iFID2
                        iLastAllyEventRaceFID = iRFID2
                        StartTimer(1.0, iTimerAllyHealed)
                    endif
                elseif akPlayer.GetDistance(kPartyComp2) <= 550.0
                    fLastAllyHealRT = fNow
                    sLastHealerRole = "player"
                    iLastHealerFID = 20
                    sLastHealTargetRole = "ally"
                    iLastAllyEventFID = iFID2
                    iLastAllyEventRaceFID = iRFID2
                    StartTimer(1.0, iTimerAllyHealed)
                endif
            endif
        endif
        iPartyComp2HP = iHP2
        bPartyComp2Bleed = bBl2
    endif

    if kPartyComp3 != None && !kPartyComp3.IsDead() && akPlayer.GetDistance(kPartyComp3) <= 2600.0
        int iHP3 = (kPartyComp3.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
        bool bBl3 = kPartyComp3.IsBleedingOut()
        ActorBase kB3 = kPartyComp3.GetActorBase()
        int iFID3 = 0
        if kB3 != None
            iFID3 = kB3.GetFormID()
        endif
        int iRFID3 = 0
        Race kR3 = kPartyComp3.GetRace()
        if kR3 != None
            iRFID3 = kR3.GetFormID()
        endif
        if (bBl3 && !bPartyComp3Bleed) || (iHP3 < 30 && (iPartyComp3HP - iHP3) >= 22)
            if !abVanillaBusy && (fNow < fLastAllyHurtRT || (fNow - fLastAllyHurtRT) >= 16.0)
                fLastAllyHurtRT = fNow
                iLastAllyEventFID = iFID3
                iLastAllyEventRaceFID = iRFID3
                StartTimer(0.8, iTimerAllyHurt)
            endif
        elseif (!bBl3 && bPartyComp3Bleed) || (iPartyComp3HP < 65 && (iHP3 - iPartyComp3HP) >= 20)
            Actor kOtherHealer3 = FindNearestPartyHealer(kPartyComp3, akPlayer, akPiper)
            if !abVanillaBusy && (fNow < fLastAllyHealRT || (fNow - fLastAllyHealRT) >= 10.0)
                if !bPlayerDidDirectHeal && kOtherHealer3 != None
                    ActorBase kOH3 = kOtherHealer3.GetActorBase()
                    if kOH3 != None
                        fLastAllyHealRT = fNow
                        sLastHealerRole = "ally"
                        iLastHealerFID = kOH3.GetFormID()
                        sLastHealTargetRole = "ally"
                        iLastAllyEventFID = iFID3
                        iLastAllyEventRaceFID = iRFID3
                        StartTimer(1.0, iTimerAllyHealed)
                    endif
                elseif akPlayer.GetDistance(kPartyComp3) <= 550.0
                    fLastAllyHealRT = fNow
                    sLastHealerRole = "player"
                    iLastHealerFID = 20
                    sLastHealTargetRole = "ally"
                    iLastAllyEventFID = iFID3
                    iLastAllyEventRaceFID = iRFID3
                    StartTimer(1.0, iTimerAllyHealed)
                endif
            endif
        endif
        iPartyComp3HP = iHP3
        bPartyComp3Bleed = bBl3
    endif

    if kPartyComp4 != None && !kPartyComp4.IsDead() && akPlayer.GetDistance(kPartyComp4) <= 2600.0
        int iHP4 = (kPartyComp4.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
        bool bBl4 = kPartyComp4.IsBleedingOut()
        ActorBase kB4 = kPartyComp4.GetActorBase()
        int iFID4 = 0
        if kB4 != None
            iFID4 = kB4.GetFormID()
        endif
        int iRFID4 = 0
        Race kR4 = kPartyComp4.GetRace()
        if kR4 != None
            iRFID4 = kR4.GetFormID()
        endif
        if (bBl4 && !bPartyComp4Bleed) || (iHP4 < 30 && (iPartyComp4HP - iHP4) >= 22)
            if !abVanillaBusy && (fNow < fLastAllyHurtRT || (fNow - fLastAllyHurtRT) >= 16.0)
                fLastAllyHurtRT = fNow
                iLastAllyEventFID = iFID4
                iLastAllyEventRaceFID = iRFID4
                StartTimer(0.8, iTimerAllyHurt)
            endif
        elseif (!bBl4 && bPartyComp4Bleed) || (iPartyComp4HP < 65 && (iHP4 - iPartyComp4HP) >= 20)
            Actor kOtherHealer4 = FindNearestPartyHealer(kPartyComp4, akPlayer, akPiper)
            if !abVanillaBusy && (fNow < fLastAllyHealRT || (fNow - fLastAllyHealRT) >= 10.0)
                if !bPlayerDidDirectHeal && kOtherHealer4 != None
                    ActorBase kOH4 = kOtherHealer4.GetActorBase()
                    if kOH4 != None
                        fLastAllyHealRT = fNow
                        sLastHealerRole = "ally"
                        iLastHealerFID = kOH4.GetFormID()
                        sLastHealTargetRole = "ally"
                        iLastAllyEventFID = iFID4
                        iLastAllyEventRaceFID = iRFID4
                        StartTimer(1.0, iTimerAllyHealed)
                    endif
                elseif akPlayer.GetDistance(kPartyComp4) <= 550.0
                    fLastAllyHealRT = fNow
                    sLastHealerRole = "player"
                    iLastHealerFID = 20
                    sLastHealTargetRole = "ally"
                    iLastAllyEventFID = iFID4
                    iLastAllyEventRaceFID = iRFID4
                    StartTimer(1.0, iTimerAllyHealed)
                endif
            endif
        endif
        iPartyComp4HP = iHP4
        bPartyComp4Bleed = bBl4
    endif
EndFunction

int Function GetPiperAffinity(Actor akPiper)
    if akPiper == None
        return 0
    endif
    if AffinityAV == None
        AffinityAV = Game.GetFormFromFile(0x000A1B80, "Fallout4.esm") as ActorValue
    endif
    if AffinityAV != None
        return akPiper.GetValue(AffinityAV) as int
    endif
    return 0
EndFunction

bool Function GetPiperIsRomantic(Actor akPiper)
    if akPiper == None
        return false
    endif
    if IsRomanticAV == None
        IsRomanticAV = Game.GetFormFromFile(0x00148DF6, "Fallout4.esm") as ActorValue
    endif
    if IsRomanticAV != None
        return akPiper.GetValue(IsRomanticAV) >= 1.0
    endif
    return false
EndFunction

bool Function GetPlayerHasGiftOfGab(Actor akPlayer)
    if akPlayer == None
        return false
    endif
    if PiperPerkCached == None
        PiperPerkCached = Game.GetFormFromFile(0x00178D54, "Fallout4.esm") as Perk
    endif
    if PiperPerkCached != None
        return akPlayer.HasPerk(PiperPerkCached)
    endif
    return false
EndFunction

bool Function GetPlayerHasLoversEmbrace(Actor akPlayer)
    if akPlayer == None
        return false
    endif
    if LoversEmbraceSpellCached == None
        LoversEmbraceSpellCached = Game.GetFormFromFile(0x000F3C1D, "Fallout4.esm") as Spell
    endif
    if LoversEmbraceSpellCached != None
        return akPlayer.HasSpell(LoversEmbraceSpellCached)
    endif
    return false
EndFunction

int Function GetPlayerRads(Actor akPlayer)
    if akPlayer == None
        return 0
    endif
    if RadsAV == None
        RadsAV = Game.GetFormFromFile(0x000002E1, "Fallout4.esm") as ActorValue
    endif
    if RadsAV != None
        return akPlayer.GetValue(RadsAV) as int
    endif
    return 0
EndFunction

bool Function HasStoryAV(Actor akPlayer, Actor akPiper, int aiFormID)
    ActorValue kAV = Game.GetFormFromFile(aiFormID, "Fallout4.esm") as ActorValue
    if kAV == None
        return false
    endif
    if akPlayer != None && akPlayer.GetValue(kAV) > 0.0
        return true
    endif
    if akPiper != None && akPiper.GetValue(kAV) > 0.0
        return true
    endif
    return false
EndFunction

string Function AppendFlag(string asList, string asFlag)
    if asList == ""
        return "\"" + asFlag + "\""
    endif
    return asList + ",\"" + asFlag + "\""
EndFunction

Function EnsureStoryAVs()
    if StoryAVs != None && StoryAVs.Length == 14
        return
    endif
    StoryAVs = new ActorValue[14]
    StoryAVs[0] = Game.GetForm(0x002488F1) as ActorValue
    StoryAVs[1] = Game.GetForm(0x002488CA) as ActorValue
    StoryAVs[2] = Game.GetForm(0x002488CC) as ActorValue
    StoryAVs[3] = Game.GetForm(0x002488CD) as ActorValue
    StoryAVs[4] = Game.GetForm(0x002488CE) as ActorValue
    StoryAVs[5] = Game.GetForm(0x002488D0) as ActorValue
    StoryAVs[6] = Game.GetForm(0x002488D1) as ActorValue
    StoryAVs[7] = Game.GetForm(0x002488D3) as ActorValue
    StoryAVs[8] = Game.GetForm(0x002488F4) as ActorValue
    StoryAVs[9] = Game.GetForm(0x002488DA) as ActorValue
    StoryAVs[10] = Game.GetForm(0x002488E1) as ActorValue
    StoryAVs[11] = Game.GetForm(0x002488E4) as ActorValue
    StoryAVs[12] = Game.GetForm(0x002488D4) as ActorValue
    StoryAVs[13] = Game.GetForm(0x002488F0) as ActorValue
EndFunction

bool Function HasCachedStoryAV(Actor akPlayer, Actor akPiper, int aiIdx)
    if StoryAVs == None || aiIdx < 0 || aiIdx >= StoryAVs.Length
        return false
    endif
    ActorValue kAV = StoryAVs[aiIdx]
    if kAV == None
        return false
    endif
    if akPlayer != None && akPlayer.GetValue(kAV) > 0.0
        return true
    endif
    if akPiper != None && akPiper.GetValue(kAV) > 0.0
        return true
    endif
    return false
EndFunction

string Function BuildStoryFlagsJson(Actor akPlayer, Actor akPiper)
    EnsureStoryAVs()
    string sFlags = ""
    if HasCachedStoryAV(akPlayer, akPiper, 0)
        sFlags = AppendFlag(sFlags, "min_concord")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 1)
        sFlags = AppendFlag(sFlags, "nick_rescued")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 2)
        sFlags = AppendFlag(sFlags, "kellogg_dead")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 3)
        sFlags = AppendFlag(sFlags, "prydwen_arrived")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 4)
        sFlags = AppendFlag(sFlags, "memory_den")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 5)
        sFlags = AppendFlag(sFlags, "virgil_found")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 6)
        sFlags = AppendFlag(sFlags, "courser_chip")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 7)
        sFlags = AppendFlag(sFlags, "breached_institute")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 8)
        sFlags = AppendFlag(sFlags, "castle_retaken")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 9)
        sFlags = AppendFlag(sFlags, "joined_railroad")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 10)
        sFlags = AppendFlag(sFlags, "joined_bos")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 11)
        sFlags = AppendFlag(sFlags, "danse_synth")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 12)
        sFlags = AppendFlag(sFlags, "institute_destroyed")
    endif
    if HasCachedStoryAV(akPlayer, akPiper, 13)
        sFlags = AppendFlag(sFlags, "institute_wins")
    endif
    return "[" + sFlags + "]"
EndFunction

Function EnsurePlayerItems()
    Actor kPlayer = Game.GetPlayer()
    if kPlayer == None
        return
    endif
    if CmdChatItem != None && kPlayer.GetItemCount(CmdChatItem) < 1
        kPlayer.AddItem(CmdChatItem, 1, true)
    endif
    if CmdAskItem != None && kPlayer.GetItemCount(CmdAskItem) < 1
        kPlayer.AddItem(CmdAskItem, 1, true)
    endif
    if CmdStoryItem != None && kPlayer.GetItemCount(CmdStoryItem) < 1
        kPlayer.AddItem(CmdStoryItem, 1, true)
    endif
    if CmdSummonItem != None && kPlayer.GetItemCount(CmdSummonItem) < 1
        kPlayer.AddItem(CmdSummonItem, 1, true)
    endif
EndFunction

int Function GetTotalCraftedCount()
    return Game.QueryStat("Weapon Mods Crafted") + Game.QueryStat("Armor Mods Crafted") + Game.QueryStat("Chems Crafted") + Game.QueryStat("Food Cooked")
EndFunction

int Function GetTotalKillsCount()
    return Game.QueryStat("People Killed") + Game.QueryStat("Animals Killed") + Game.QueryStat("Creatures Killed") + Game.QueryStat("Robots Killed") + Game.QueryStat("Synths Killed") + Game.QueryStat("Turrets Killed")
EndFunction

Function RegisterAllGameplayEvents(Actor akPlayer, Actor akPiper)
    if akPlayer == None || akPiper == None
        return
    endif
    EnsureQuestArrays()
    if iSensorEventsVersion >= 213
        return
    endif
    AddInventoryEventFilter(None)
    RegisterForMenuOpenCloseEvent("LoadingMenu")
    RegisterForMenuOpenCloseEvent("PipboyMenu")
    RegisterForMenuOpenCloseEvent("PauseMenu")
    RegisterForMenuOpenCloseEvent("WorkshopMenu")
    RegisterForMenuOpenCloseEvent("BarterMenu")
    RegisterForMenuOpenCloseEvent("ContainerMenu")
    RegisterForMenuOpenCloseEvent("ExamineMenu")
    RegisterForMenuOpenCloseEvent("LevelUpMenu")
    RegisterForRemoteEvent(akPiper, "OnItemAdded")
    RegisterForRemoteEvent(akPiper, "OnItemEquipped")
    RegisterForRemoteEvent(akPiper, "OnCombatStateChanged")
    RegisterForRemoteEvent(akPiper, "OnKill")
    RegisterForRemoteEvent(akPlayer, "OnItemAdded")
    RegisterForRemoteEvent(akPlayer, "OnItemRemoved")
    RegisterForRemoteEvent(akPlayer, "OnItemEquipped")
    RegisterForRemoteEvent(akPlayer, "OnPlayerSwimming")
    RegisterForRemoteEvent(akPlayer, "OnSit")
    RegisterForRemoteEvent(akPlayer, "OnGetUp")
    RegisterForRemoteEvent(akPlayer, "OnCombatStateChanged")
    RegisterForRemoteEvent(akPlayer, "OnKill")
    RegisterForRemoteEvent(akPlayer, "OnPlayerHealTeammate")
    RegisterForRemoteEvent(akPlayer, "OnEnterSneaking")
    RegisterForRemoteEvent(akPlayer, "OnPlayerFallLongDistance")
    RegisterForRemoteEvent(akPlayer, "OnPlayerEnterVertibird")
    RegisterForRemoteEvent(akPlayer, "OnCripple")
    RegisterForRemoteEvent(akPlayer, "OnPlayerLoadGame")
    RegisterForRemoteEvent(akPlayer, "OnLocationChange")
    RegisterForRadiationDamageEvent(akPlayer)
    RegisterForPlayerSleep()
    RegisterForPlayerWait()
    Weapon kInitWeap = akPiper.GetEquippedWeapon()
    if kInitWeap != None
        iLastPiperWeapFID = kInitWeap.GetFormID()
    endif
    Weapon kInitPWeap = akPlayer.GetEquippedWeapon()
    if kInitPWeap != None
        iLastPlayerWeapFID = kInitPWeap.GetFormID()
    endif
    iLastPlayerRads = GetPlayerRads(akPlayer)
    iLastLocksPicked = Game.QueryStat("Locks Picked")
    iLastComputersHacked = Game.QueryStat("Computers Hacked")
    iLastModsCrafted = GetTotalCraftedCount()
    iLastTotalKills = GetTotalKillsCount()
    bWasInPowerArmor = akPlayer.IsInPowerArmor()
    bWasOverEncumbered = akPlayer.IsOverEncumbered()
    bWasTrespassing = akPlayer.IsTrespassing()
    bWasRadioOn = Game.IsPlayerRadioOn()
    if bWasRadioOn
        iLastRadioFreq = (Game.GetPlayerRadioFrequency() * 10.0) as int
    endif
    fLastGameTime = Utility.GetCurrentGameTime()
    RefreshPartyCompanions(akPlayer, akPiper)
    RefreshActiveQuestsCache()
    iLastPrimaryQuestFID = iCurTopQuestFID
    iLastPrimaryQuestStage = iCurTopQuestStage
    iLastPrimaryObjSig = iCurTopObjSig
    iLastActiveQuestCount = iCurFoundActiveCount
    bRemoteEventsRegistered = true
    iSensorEventsVersion = 213
EndFunction

Event OnMenuOpenCloseEvent(string asMenuName, bool abOpening)
    if asMenuName == ""
        return
    endif
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_MENU] {\"menu\":\"" + asMenuName + "\",\"opening\":" + BoolToJson(abOpening) + ",\"rt\":" + Utility.GetCurrentRealTime() + "}")
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
    Debug.OpenUserLog("PiperCompanionBridge")
    bHasCachedWorldMeta = false
    bWasInMenu = false
    fCombatEndPendingRT = -999.0
    fLastLipPollRT = -999.0
    fLastReactiveEmitRT = -999.0
    fLastFullTelemetryRT = -999.0
    fLastLipSafeCheckRT = -999.0
    bCachedLipSafe = false
    iLastLoopMs = 0
    iLastTelemetryLocFID = -1
    iLastTelemetryCellFID = -1
    VoiceDriverQuestCached = None
    IsDedicatedVoiceDriverActive()
    StartTimer(0.12, iTimerLipSync)
    EmitSnapshot("telemetry_sync", true)
    ApplyEngineRuntimeINIFixes()
    EnsurePlayerItems()
    bModCompanionBasesProbed = false
    bOnKillBusy = false
    iLastCombatEnemyFID = 0
    iLastCombatEnemyRaceFID = 0
    kTrackedEnemy1 = None
    kTrackedEnemy2 = None
    kTrackedEnemy3 = None
    CachedActiveQuests = None
    iLastSeenWthrClass = -1
    iLastSeenWthrFID = 0
    iLastTimePeriod = -1
    bWasDarkPlace = false
    iLastArrivedCellFID = 0
    sEnvShiftKind = ""
    fLastPartySpatialScanRT = -999.0
    Actor kPlayerLG = Game.GetPlayer()
    Actor kPiperLG = GetPiperActor()
    if kPlayerLG != None && kPiperLG != None
        RegisterAllGameplayEvents(kPlayerLG, kPiperLG)
    endif
    if kPlayerLG != None
        if !bCompletedBaselineReady
            SeedCompletedQuestsBaseline(kPlayerLG)
        else
            iLastQuestsCompletedStat = Game.QueryStat("Quests Completed")
        endif
        iQuestPollTick = 7
    endif
    StartTimer(2.5, iTimerLoop)
EndEvent

Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
    Actor kPlayerLC = Game.GetPlayer()
    if kPlayerLC == None || akSender != kPlayerLC
        return
    endif
    fLastLipSafeCheckRT = -999.0
    iLastCombatEnemyFID = 0
    iLastCombatEnemyRaceFID = 0
    kNotable1 = None
    kNotable2 = None
    kNotable3 = None
    kNotable4 = None
    kNotable5 = None
    sCachedNotablesJson = ""
    sCachedNearbyJson = ""
    iCachedMarkerFID = 0
    iCachedMarkerDistM = -1
    sCachedMarkerDir = ""
    bHasCachedWorldMeta = false
    fLastPartySpatialScanRT = -999.0
    Debug.OpenUserLog("PiperCompanionBridge")
    EmitSnapshot("telemetry_sync", true)
EndEvent

Event Actor.OnCombatStateChanged(Actor akSender, Actor akTarget, int aeCombatState)
    fLastLipSafeCheckRT = -999.0
    Actor kPiper = GetPiperActor()
    if kPiper != None && aeCombatState != 0
        ClearCompanionLookAtIfActive(kPiper)
    endif
    if akTarget != None && !akTarget.IsDead()
        if kTrackedEnemy1 == None || kTrackedEnemy1.IsDead()
            kTrackedEnemy1 = akTarget
        elseif kTrackedEnemy2 == None || kTrackedEnemy2.IsDead()
            kTrackedEnemy2 = akTarget
        else
            kTrackedEnemy3 = akTarget
        endif
    endif
EndEvent

Function HandleOnKill(Actor akSender, Actor akVictim, float afNow)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None
        return
    endif
    if !bCachedPiperActive && !IsPiperActiveCompanion(kPlayer, kPiper)
        EmitDiag("combat_kill", "OnKill", "skipped", "piper_not_active", 0.0, false, kPlayer.IsInCombat())
        return
    endif
    string sSceneKillReason = GetSceneBlockingReason(kPiper, kPlayer)
    if sSceneKillReason != ""
        EmitDiag("combat_kill", "OnKill", "skipped", "scene:" + sSceneKillReason, 0.0, kPiper.IsTalking(), kPlayer.IsInCombat())
        return
    endif
    int iKillsNowHK = GetTotalKillsCount()
    bool bPlayerStatUpHK = (iLastTotalKills >= 0 && iKillsNowHK > iLastTotalKills)
    iLastTotalKills = iKillsNowHK
    Actor kRealKiller = akVictim.GetKiller()
    if kRealKiller == kPiper
        sLastKillerRole = "piper"
        iLastKillerFID = 0x00002F1E
    elseif kRealKiller != None && kRealKiller != kPlayer
        if IsPartyCompanionActor(kRealKiller) || CheckCandidateIsCompanion(kRealKiller, kPlayer, kPiper)
            AddOrRefreshPartySlot(kRealKiller, kPlayer, kPiper)
            sLastKillerRole = "ally"
            ActorBase kRKB = kRealKiller.GetActorBase()
            if kRKB != None
                iLastKillerFID = kRKB.GetFormID()
            else
                iLastKillerFID = 0
            endif
        elseif bPlayerStatUpHK
            ; Non-player actor (e.g., settlement turret/ally/mod follower) bumped Pip-Boy kill stats: NEVER credit player
            sLastKillerRole = "team"
            iLastKillerFID = 0
        else
            EmitDiag("combat_kill", "OnKill", "skipped", "non_party_killer", 0.0, kPiper.IsTalking(), kPlayer.IsInCombat())
            return
        endif
    elseif akSender == kPiper
        sLastKillerRole = "piper"
        iLastKillerFID = 0x00002F1E
    elseif akSender != kPlayer
        if !IsPartyCompanionActor(akSender) && !CheckCandidateIsCompanion(akSender, kPlayer, kPiper)
            return
        endif
        sLastKillerRole = "ally"
        ActorBase kKillerBase = akSender.GetActorBase()
        if kKillerBase != None
            iLastKillerFID = kKillerBase.GetFormID()
        else
            iLastKillerFID = 0
        endif
    elseif kRealKiller == kPlayer
        bool bPlayerEngagedDirect = kPlayer.IsWeaponDrawn() || kPlayer.IsInCombat()
        if bPlayerEngagedDirect
            sLastKillerRole = "player"
            iLastKillerFID = 20
        else
            sLastKillerRole = "team"
            iLastKillerFID = 0
        endif
    else
        ; akSender == kPlayer and kRealKiller == None: Pip-Boy stats ALSO increment on companion kills in FO4, so NEVER trust bPlayerStatUpHK alone!
        bool bPlayerEngagedHK = kPlayer.IsWeaponDrawn() || kPlayer.IsInCombat()
        bool bPiperEngagedHK = kPiper.IsWeaponDrawn() || kPiper.IsInCombat()
        bool bAllyPresentHK = (kPartyComp1 != None || kPartyComp2 != None || kPartyComp3 != None || kPartyComp4 != None)
        if !bPlayerEngagedHK
            if bPiperEngagedHK && !bAllyPresentHK
                sLastKillerRole = "piper"
                iLastKillerFID = 0x00002F1E
            else
                sLastKillerRole = "team"
                iLastKillerFID = 0
            endif
        elseif bPiperEngagedHK || bAllyPresentHK
            sLastKillerRole = "team"
            iLastKillerFID = 0
        else
            sLastKillerRole = "player"
            iLastKillerFID = 20
        endif
    endif
    kLastKilledEnemy = akVictim
    ActorBase kVicBase = akVictim.GetActorBase()
    if kVicBase != None
        iLastKilledEnemyFID = kVicBase.GetFormID()
    else
        iLastKilledEnemyFID = 0
    endif
    Race kVicRace = akVictim.GetRace()
    if kVicRace != None
        iLastKilledEnemyRaceFID = kVicRace.GetFormID()
    else
        iLastKilledEnemyRaceFID = 0
    endif
    sLastKilledEnemyFaction = DetectActorFactionTag(akVictim)
    bLastKilledEnemyPA = akVictim.IsInPowerArmor()
    Weapon kVicWeap = akVictim.GetEquippedWeapon()
    if kVicWeap != None
        iLastKilledEnemyWeapFID = kVicWeap.GetFormID()
    else
        iLastKilledEnemyWeapFID = 0
    endif
    if kPlayer.IsInCombat() || kPiper.IsInCombat()
        if iLastKilledEnemyFID != 0
            iLastCombatEnemyFID = iLastKilledEnemyFID
        endif
        if iLastKilledEnemyRaceFID != 0
            iLastCombatEnemyRaceFID = iLastKilledEnemyRaceFID
        endif
        sLastCombatEnemyFaction = sLastKilledEnemyFaction
        bLastCombatEnemyPA = bLastKilledEnemyPA
        iLastCombatEnemyWeapFID = iLastKilledEnemyWeapFID
    endif
    float fNowEnd = Utility.GetCurrentRealTime()
    if fNowEnd >= afNow && (fNowEnd - afNow) > 4.0
        EmitDiag("combat_kill", "OnKill", "skipped", "papyrus_stale_4s", fNowEnd - afNow, kPiper.IsTalking(), kPlayer.IsInCombat())
        return
    endif
    if fLastCombatKillRT > 0.0 && fNowEnd >= fLastCombatKillRT && (fNowEnd - fLastCombatKillRT) < 3.5
        EmitDiag("combat_kill", "OnKill", "skipped", "cooldown_3.5s", fNowEnd - fLastCombatKillRT, kPiper.IsTalking(), kPlayer.IsInCombat())
        return
    endif
    fLastCombatKillRT = fNowEnd
    sLastEvSrc = "OnKill"
    fLastEvDetectRT = afNow
    EmitSnapshot("combat_kill")
EndFunction

Event Actor.OnKill(Actor akSender, Actor akVictim)
    if akSender == None || akVictim == None || bOnKillBusy
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fLastCombatKillRT > 0.0 && fNow >= fLastCombatKillRT && (fNow - fLastCombatKillRT) < 3.5
        return
    endif
    if fLastCombatStartRT > 0.0 && fNow >= fLastCombatStartRT && (fNow - fLastCombatStartRT) < 1.5
        return
    endif
    bOnKillBusy = true
    HandleOnKill(akSender, akVictim, fNow)
    bOnKillBusy = false
EndEvent

Event Actor.OnPlayerHealTeammate(Actor akSender, Actor akTeammate)
    if akTeammate == None
        return
    endif
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    fLastPlayerDirectHealRT = fNow
    if akTeammate == kPiper
        if !IsVanillaDialogueActive(kPlayer, kPiper)
            EmitSnapshot("companion_recovered")
        endif
        return
    endif
    if fNow < fLastAllyHealRT || (fNow - fLastAllyHealRT) >= 10.0
        fLastAllyHealRT = fNow
        sLastHealerRole = "player"
        iLastHealerFID = 20
        sLastHealTargetRole = "ally"
        ActorBase kTB = akTeammate.GetActorBase()
        if kTB != None
            iLastAllyEventFID = kTB.GetFormID()
        endif
        Race kTR = akTeammate.GetRace()
        if kTR != None
            iLastAllyEventRaceFID = kTR.GetFormID()
        endif
        StartTimer(0.8, iTimerAllyHealed)
    endif
EndEvent

Event Actor.OnEnterBleedout(Actor akSender)
    if akSender == None
        return
    endif
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    if akSender != kPiper && akSender != kPlayer && IsPartyCompanionActor(akSender)
        float fNow = Utility.GetCurrentRealTime()
        if fNow < fLastAllyHurtRT || (fNow - fLastAllyHurtRT) >= 16.0
            fLastAllyHurtRT = fNow
            ActorBase kAB = akSender.GetActorBase()
            if kAB != None
                iLastAllyEventFID = kAB.GetFormID()
            endif
            Race kAR = akSender.GetRace()
            if kAR != None
                iLastAllyEventRaceFID = kAR.GetFormID()
            endif
            StartTimer(0.6, iTimerAllyHurt)
        endif
    endif
EndEvent

Event Actor.OnEnterSneaking(Actor akSender)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || akSender != kPlayer || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    if kPlayer.IsInCombat() || Utility.IsInMenuMode()
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fNow < fLastPlayerSneakRT || (fNow - fLastPlayerSneakRT) >= 30.0
        fLastPlayerSneakRT = fNow
        StartTimer(1.2, iTimerPlayerSneak)
    endif
EndEvent

Event Actor.OnPlayerFallLongDistance(Actor akSender, float afDamage)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || akSender != kPlayer || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fNow < fLastPlayerFallRT || (fNow - fLastPlayerFallRT) >= 45.0
        fLastPlayerFallRT = fNow
        StartTimer(0.8, iTimerPlayerFall)
    endif
EndEvent

Event Actor.OnPlayerEnterVertibird(Actor akSender, ObjectReference akVertibird)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || akSender != kPlayer || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fNow < fLastPlayerVertRT || (fNow - fLastPlayerVertRT) >= 60.0
        fLastPlayerVertRT = fNow
        StartTimer(1.5, iTimerPlayerVert)
    endif
EndEvent

Event Actor.OnCripple(Actor akSender, ActorValue akActorValue, bool abCrippled)
    if !abCrippled
        return
    endif
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || akSender != kPlayer || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fNow < fLastPlayerCrippleRT || (fNow - fLastPlayerCrippleRT) >= 55.0
        fLastPlayerCrippleRT = fNow
        StartTimer(1.0, iTimerPlayerCripple)
    endif
EndEvent

Event ObjectReference.OnItemAdded(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
    if akBaseItem == None || akSender == None
        return
    endif
    if akBaseItem == CmdChatItem || akBaseItem == CmdAskItem || akBaseItem == CmdStoryItem || akBaseItem == CmdSummonItem
        return
    endif
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None
        return
    endif

    ; Check if player just gave a healing item / Stimpak / Repair Kit to an external party companion (Heather, Ivy, Lucy, etc.)
    Actor kSenderActor = akSender as Actor
    if kSenderActor != None && kSenderActor != kPlayer && kSenderActor != kPiper && IsPartyCompanionActor(kSenderActor)
        if (akBaseItem as Potion) != None
            if akSourceContainer == None || akSourceContainer == (kPlayer as ObjectReference)
                float fNowH = Utility.GetCurrentRealTime()
                fLastPlayerDirectHealRT = fNowH
                if fNowH < fLastAllyHealRT || (fNowH - fLastAllyHealRT) >= 10.0
                    fLastAllyHealRT = fNowH
                    sLastHealerRole = "player"
                    iLastHealerFID = 20
                    sLastHealTargetRole = "ally"
                    ActorBase kSB = kSenderActor.GetActorBase()
                    if kSB != None
                        iLastAllyEventFID = kSB.GetFormID()
                    endif
                    Race kSR = kSenderActor.GetRace()
                    if kSR != None
                        iLastAllyEventRaceFID = kSR.GetFormID()
                    endif
                    StartTimer(1.0, iTimerAllyHealed)
                endif
            endif
        endif
        return
    endif

    if akSender == (kPiper as ObjectReference)
        if akSourceContainer != None && akSourceContainer != (kPlayer as ObjectReference)
            return
        endif
        if (akBaseItem as Ammo) != None
            return
        endif
        string sKind = "item"
        if (akBaseItem as Weapon) != None
            sKind = "weapon"
        elseif (akBaseItem as Armor) != None
            sKind = "armor"
        elseif (akBaseItem as Potion) != None
            sKind = "aid"
        endif
        iLastGivenItemFID = akBaseItem.GetFormID()
        sLastGivenItemKind = sKind
        StartTimer(0.7, iTimerItemGiven)
        return
    endif

    if akSender == (kPlayer as ObjectReference)
        if !IsPiperActiveCompanion(kPlayer, kPiper) || aiItemCount <= 0
            return
        endif
        float fNow = Utility.GetCurrentRealTime()
        int iFID = akBaseItem.GetFormID()
        int iUnitVal = akBaseItem.GetGoldValue()
        if iFID == 0x0000000F && iUnitVal <= 0
            iUnitVal = 1
        endif
        bool bSpecialCollectible = (((akBaseItem as Book) != None) && iUnitVal >= 50) || (iFID >= 0x00178B51 && iFID <= 0x00178B64)
        if !bSpecialCollectible && iFID != 0x0000000F && iUnitVal <= 0 && akItemReference == None && akSourceContainer == None
            return
        endif
        if !bSpecialCollectible && kPlayer.IsInCombat()
            return
        endif
        float fReqCD = 6.0
        if fLastPlayerPickupRT > 0.0 && fNow >= fLastPlayerPickupRT && (fNow - fLastPlayerPickupRT) < fReqCD
            return
        endif

        if iBestPickupScore < 0 || fPickupWindowStartRT <= 0.0 || fNow < fPickupWindowStartRT || (fNow - fPickupWindowStartRT) > 18.0
            iPlayerPickupBatchTotal = 0
            iBestPickupScore = -1
            fPickupWindowStartRT = fNow
        endif
        iPlayerPickupBatchTotal += 1

        int iStackVal = iUnitVal * aiItemCount

        string sCandKind = ""
        int iCandScore = -1
        if iFID >= 0x00178B51 && iFID <= 0x00178B64
            sCandKind = "bobblehead"
            iCandScore = 1000000 + iStackVal
        elseif (akBaseItem as Book) != None && iUnitVal >= 50
            sCandKind = "magazine"
            iCandScore = 500000 + iStackVal
        elseif (akBaseItem as Book) != None
            if akItemReference != None || akSourceContainer != None
                sCandKind = "note"
                iCandScore = 450 + iStackVal
            endif
        elseif (akBaseItem as Weapon) != None
            sCandKind = "weapon"
            iCandScore = 2000 + iStackVal
        elseif (akBaseItem as Armor) != None
            sCandKind = "armor"
            iCandScore = 1500 + iStackVal
        elseif iFID == 0x0000000F
            if aiItemCount >= 15
                sCandKind = "caps"
                iCandScore = 300 + aiItemCount
            endif
        elseif (akBaseItem as Potion) != None
            if iStackVal >= 35
                sCandKind = "aid"
                iCandScore = 400 + iStackVal
            endif
        elseif (akBaseItem as Ammo) != None
            if iStackVal >= 50
                sCandKind = "ammo"
                iCandScore = 250 + iStackVal
            endif
        elseif (akBaseItem as MiscObject) != None
            if iStackVal >= 35 || (akSourceContainer == None && (fLastPlayerPickupRT <= 0.0 || (fNow - fLastPlayerPickupRT) >= 25.0))
                sCandKind = "item"
                iCandScore = 260 + iStackVal
            endif
        endif

        if iCandScore > iBestPickupScore && iCandScore > 0
            iBestPickupScore = iCandScore
            iLastPlayerPickupFID = iFID
            sLastPlayerPickupKind = sCandKind
            iLastPlayerPickupCount = aiItemCount
            iLastPlayerPickupVal = iStackVal
        endif

        if iBestPickupScore > 0
            if Utility.IsInMenuMode()
                StartTimer(0.85, iTimerPlayerPickup)
            else
                StartTimer(0.50, iTimerPlayerPickup)
            endif
        endif
    endif
EndEvent

Event Actor.OnItemEquipped(Actor akSender, Form akBaseObject, ObjectReference akReference)
    if akBaseObject == None || akSender == None
        return
    endif
    if akBaseObject == CmdChatItem || akBaseObject == CmdAskItem || akBaseObject == CmdStoryItem || akBaseObject == CmdSummonItem
        return
    endif
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None
        return
    endif

    if akSender == kPiper
        if (akBaseObject as Weapon) != None
            int iNewWFID = akBaseObject.GetFormID()
            if iNewWFID != iLastPiperWeapFID
                iLastPiperWeapFID = iNewWFID
                iLastGivenItemFID = iNewWFID
                sLastGivenItemKind = "weapon"
                StartTimer(0.7, iTimerItemGiven)
            endif
        elseif (akBaseObject as Armor) != None
            int iNewAFID = akBaseObject.GetFormID()
            if iNewAFID != iLastPiperArmorFID
                iLastPiperArmorFID = iNewAFID
                iLastGivenItemFID = iNewAFID
                sLastGivenItemKind = "armor"
                StartTimer(0.7, iTimerItemGiven)
            endif
        endif
        return
    endif

    if akSender == kPlayer
        if (akBaseObject as Potion) != None
            fLastPlayerPotionUsedRT = Utility.GetCurrentRealTime()
            return
        endif
        if !IsPiperActiveCompanion(kPlayer, kPiper)
            return
        endif
        float fNow = Utility.GetCurrentRealTime()
        float fMinCD = 10.0
        if kPlayer.IsInCombat()
            fMinCD = 30.0
        endif
        if (akBaseObject as Weapon) != None
            int iNewPWFID = akBaseObject.GetFormID()
            if iNewPWFID != iLastPlayerWeapFID && iNewPWFID != iLastPlayerPickupFID
                iLastPlayerWeapFID = iNewPWFID
                if fNow < fLastPlayerGearRT || (fNow - fLastPlayerGearRT) >= fMinCD
                    fLastPlayerGearRT = fNow
                    iLastPlayerGearFID = iNewPWFID
                    sLastPlayerGearKind = "weapon"
                    StartTimer(0.8, iTimerPlayerGear)
                endif
            endif
        elseif (akBaseObject as Armor) != None
            int iNewPAFID = akBaseObject.GetFormID()
            if iNewPAFID != iLastPlayerArmorFID
                iLastPlayerArmorFID = iNewPAFID
                if fNow < fLastPlayerGearRT || (fNow - fLastPlayerGearRT) >= 10.0
                    fLastPlayerGearRT = fNow
                    iLastPlayerGearFID = iNewPAFID
                    sLastPlayerGearKind = "armor"
                    StartTimer(0.8, iTimerPlayerGear)
                endif
            endif
        endif
    endif
EndEvent

Event Actor.OnPlayerSwimming(Actor akSender)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fNow < fLastPlayerSwimRT || (fNow - fLastPlayerSwimRT) >= 25.0
        fLastPlayerSwimRT = fNow
        StartTimer(1.2, iTimerPlayerSwim)
    endif
EndEvent

Event OnRadiationDamage(ObjectReference akTarget, bool abIngested)
    Actor kPlayer = Game.GetPlayer()
    if kPlayer != None
        RegisterForRadiationDamageEvent(kPlayer)
    endif
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if fNow < fLastPlayerRadsRT || (fNow - fLastPlayerRadsRT) >= 22.0
        fLastPlayerRadsRT = fNow
        StartTimer(1.2, iTimerPlayerRads)
    endif
EndEvent

Event ObjectReference.OnItemRemoved(ObjectReference akSender, Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)
    if akBaseItem == None || akSender == None
        return
    endif
    if akBaseItem == CmdChatItem || akBaseItem == CmdAskItem || akBaseItem == CmdStoryItem || akBaseItem == CmdSummonItem
        return
    endif
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || akSender != (kPlayer as ObjectReference)
        return
    endif
    if !IsPiperActiveCompanion(kPlayer, kPiper) || kPlayer.IsInCombat()
        return
    endif
    if akDestContainer != None || (akBaseItem as Ammo) != None || (akBaseItem as Potion) != None
        return
    endif
    if akItemReference != None
        float fNow = Utility.GetCurrentRealTime()
        if fNow < fLastPlayerDropRT || (fNow - fLastPlayerDropRT) >= 15.0
            fLastPlayerDropRT = fNow
            iLastDroppedItemFID = akBaseItem.GetFormID()
            StartTimer(1.4, iTimerPlayerDrop)
        endif
    endif
EndEvent

Event Actor.OnSit(Actor akSender, ObjectReference akFurniture)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || akSender != kPlayer || akFurniture == None
        return
    endif
    if !IsPiperActiveCompanion(kPlayer, kPiper) || kPlayer.IsInCombat()
        return
    endif
    Form kBaseFurn = akFurniture.GetBaseObject()
    if kBaseFurn != None
        iLastFurnitureFID = kBaseFurn.GetFormID()
    endif
    iSitModsBaseline = GetTotalCraftedCount()
    float fNow = Utility.GetCurrentRealTime()
    if fNow < fLastPlayerSitRT || (fNow - fLastPlayerSitRT) >= 25.0
        fLastPlayerSitRT = fNow
        StartTimer(1.8, iTimerPlayerSit)
    endif
EndEvent

Event Actor.OnGetUp(Actor akSender, ObjectReference akFurniture)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || akSender != kPlayer
        return
    endif
    if !IsPiperActiveCompanion(kPlayer, kPiper) || kPlayer.IsInCombat()
        return
    endif
    if akFurniture != None
        Form kBaseFurn = akFurniture.GetBaseObject()
        if kBaseFurn != None
            iLastFurnitureFID = kBaseFurn.GetFormID()
        endif
    endif
    int iModsNow = GetTotalCraftedCount()
    float fNow = Utility.GetCurrentRealTime()
    if iModsNow > iSitModsBaseline || (iLastModsCrafted >= 0 && iModsNow > iLastModsCrafted)
        iLastModsCrafted = iModsNow
        iSitModsBaseline = iModsNow
        if fNow < fLastPlayerModRT || (fNow - fLastPlayerModRT) >= 15.0
            fLastPlayerModRT = fNow
            StartTimer(1.2, iTimerPlayerMod)
        endif
    elseif fNow < fLastPlayerGetUpRT || (fNow - fLastPlayerGetUpRT) >= 40.0
        fLastPlayerGetUpRT = fNow
        StartTimer(1.4, iTimerPlayerGetUp)
    endif
EndEvent

Event OnPlayerSleepStop(bool abInterrupted, ObjectReference akBed)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    if akBed != None
        Form kBaseBed = akBed.GetBaseObject()
        if kBaseBed != None
            iLastFurnitureFID = kBaseBed.GetFormID()
        endif
    endif
    float fNow = Utility.GetCurrentRealTime()
    fLastPlayerSleepRT = fNow
    float fNowGT = Utility.GetCurrentGameTime()
    if fLastGameTime > 0.0 && fNowGT > fLastGameTime
        int iHrs = ((fNowGT - fLastGameTime) * 24.0 + 0.5) as int
        if iHrs < 1
            iHrs = 1
        endif
        iLastSleepWaitHours = iHrs
    else
        iLastSleepWaitHours = 6
    endif
    fLastGameTime = fNowGT
    StartTimer(1.5, iTimerPlayerSleep)
EndEvent

Event OnPlayerWaitStop(bool abInterrupted)
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer == None || kPiper == None || !IsPiperActiveCompanion(kPlayer, kPiper)
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    fLastPlayerWaitRT = fNow
    float fNowGT = Utility.GetCurrentGameTime()
    if fLastGameTime > 0.0 && fNowGT > fLastGameTime
        int iHrs = ((fNowGT - fLastGameTime) * 24.0 + 0.5) as int
        if iHrs < 1
            iHrs = 1
        endif
        iLastSleepWaitHours = iHrs
    else
        iLastSleepWaitHours = 3
    endif
    fLastGameTime = fNowGT
    StartTimer(1.4, iTimerPlayerWait)
EndEvent

Event OnQuestInit()
    ApplyEngineRuntimeINIFixes()
    Debug.OpenUserLog("PiperCompanionBridge")
    StartTimer(2.5, iTimerStartup)
EndEvent

Event OnTimer(int aiTimerID)
    if aiTimerID == iTimerStartup
        ApplyEngineRuntimeINIFixes()
        Debug.OpenUserLog("PiperCompanionBridge")
        IsDedicatedVoiceDriverActive()
        StartTimer(0.15, iTimerLipSync)
        EmitSnapshot("telemetry_sync", true)
        EnsurePlayerItems()
        bInitialized = true
        Actor kPlayerInit = Game.GetPlayer()
        Actor kPiperInit = GetPiperActor()
        if kPiperInit != None
            fLastAffinityVal = GetPiperAffinity(kPiperInit) as float
            RegisterAllGameplayEvents(kPlayerInit, kPiperInit)
        endif
        Debug.Notification("[Puente IA de Publick Occurrences vinculado a Piper Wright | Pulsa F8 para chatear]")
        StartTimer(2.5, iTimerLoop)
    elseif aiTimerID == iTimerItemGiven
        Actor kPlayerG = Game.GetPlayer()
        Actor kPiperG = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerG, kPiperG)
            StartTimer(1.5, iTimerItemGiven)
        elseif iLastGivenItemFID != 0
            iHeartbeatCounter = 0
            EmitSnapshot("companion_item_given")
        endif
    elseif aiTimerID == iTimerPlayerPickup
        Actor kPlayerP = Game.GetPlayer()
        Actor kPiperP = GetPiperActor()
        float fNowPkT = Utility.GetCurrentRealTime()
        if fPickupWindowStartRT > 0.0 && fNowPkT >= fPickupWindowStartRT && (fNowPkT - fPickupWindowStartRT) > 22.0
            ; Expired while stuck in long menu/dialogue — discard rather than speaking late
            iLastPlayerPickupFID = 0
            iBestPickupScore = -1
            iPlayerPickupBatchTotal = 0
        elseif Utility.IsInMenuMode() || IsActiveSceneBlockingSpeech(kPiperP, kPlayerP)
            StartTimer(0.35, iTimerPlayerPickup)
        elseif iLastPlayerPickupFID != 0
            fLastPlayerPickupRT = fNowPkT
            iHeartbeatCounter = 0
            sLastEvSrc = "timer_pickup"
            if fPickupWindowStartRT > 0.0
                fLastEvDetectRT = fPickupWindowStartRT
            else
                fLastEvDetectRT = fNowPkT
            endif
            EmitSnapshot("player_pickup")
        endif
    elseif aiTimerID == iTimerPlayerGear
        Actor kPlayerE = Game.GetPlayer()
        Actor kPiperE = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerE, kPiperE)
            StartTimer(1.5, iTimerPlayerGear)
        elseif iLastPlayerGearFID != 0
            iHeartbeatCounter = 0
            EmitSnapshot("player_gear_changed")
        endif
    elseif aiTimerID == iTimerPlayerSwim
        Actor kPlayerS = Game.GetPlayer()
        Actor kPiperS = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerS, kPiperS)
            StartTimer(1.5, iTimerPlayerSwim)
        else
            iHeartbeatCounter = 0
            EmitSnapshot("player_swimming")
        endif
    elseif aiTimerID == iTimerPlayerRads
        Actor kPlayerR = Game.GetPlayer()
        Actor kPiperR = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerR, kPiperR)
            StartTimer(1.5, iTimerPlayerRads)
        else
            iHeartbeatCounter = 0
            EmitSnapshot("player_rads")
        endif
    elseif aiTimerID == iTimerPlayerDrop
        Actor kPlayerDr = Game.GetPlayer()
        Actor kPiperDr = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerDr, kPiperDr)
            StartTimer(1.5, iTimerPlayerDrop)
        elseif iLastDroppedItemFID != 0
            iHeartbeatCounter = 0
            EmitSnapshot("player_drop_item")
        endif
    elseif aiTimerID == iTimerPlayerSit
        Actor kPlayerSt = Game.GetPlayer()
        Actor kPiperSt = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerSt, kPiperSt)
            iHeartbeatCounter = 0
            EmitSnapshot("player_sit_furniture")
        endif
    elseif aiTimerID == iTimerPlayerGetUp
        Actor kPlayerGu = Game.GetPlayer()
        Actor kPiperGu = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerGu, kPiperGu)
            iHeartbeatCounter = 0
            EmitSnapshot("player_get_up")
        endif
    elseif aiTimerID == iTimerPlayerSleep
        Actor kPlayerSl = Game.GetPlayer()
        Actor kPiperSl = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerSl, kPiperSl)
            StartTimer(1.5, iTimerPlayerSleep)
        else
            iHeartbeatCounter = 0
            EmitSnapshot("player_sleep")
        endif
    elseif aiTimerID == iTimerPlayerWait
        Actor kPlayerWt = Game.GetPlayer()
        Actor kPiperWt = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerWt, kPiperWt)
            StartTimer(1.5, iTimerPlayerWait)
        else
            iHeartbeatCounter = 0
            EmitSnapshot("player_wait")
        endif
    elseif aiTimerID == iTimerPlayerLock
        Actor kPlayerLk = Game.GetPlayer()
        Actor kPiperLk = GetPiperActor()
        float fNowLkT = Utility.GetCurrentRealTime()
        bool bOurAILipLk = bWasAILipSyncing || (bOurSayStarted && fLastOurSayCallRT > 0.0 && fNowLkT >= fLastOurSayCallRT && (fNowLkT - fLastOurSayCallRT) < 0.35)
        if kPiperLk != None && kPiperLk.IsTalking() && !bOurAILipLk
            ; Vanilla Piper already spoke her native lockpicking reaction — cancel AI duplicate!
            fLockDetectedRT = -999.0
        elseif fLockDetectedRT > 0.0 && fNowLkT >= fLockDetectedRT && (fNowLkT - fLockDetectedRT) > 6.5
            ; Expired in container/menu — NEVER replay lockpick comments later while walking around!
            fLockDetectedRT = -999.0
        elseif Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerLk, kPiperLk)
            StartTimer(1.2, iTimerPlayerLock)
        elseif fLockDetectedRT > 0.0
            fLockDetectedRT = -999.0
            iHeartbeatCounter = 0
            EmitSnapshot("player_lockpicking")
        endif
    elseif aiTimerID == iTimerPlayerHack
        Actor kPlayerHk = Game.GetPlayer()
        Actor kPiperHk = GetPiperActor()
        float fNowHkT = Utility.GetCurrentRealTime()
        bool bOurAILipHk = bWasAILipSyncing || (bOurSayStarted && fLastOurSayCallRT > 0.0 && fNowHkT >= fLastOurSayCallRT && (fNowHkT - fLastOurSayCallRT) < 0.35)
        if kPiperHk != None && kPiperHk.IsTalking() && !bOurAILipHk
            fHackDetectedRT = -999.0
        elseif fHackDetectedRT > 0.0 && fNowHkT >= fHackDetectedRT && (fNowHkT - fHackDetectedRT) > 8.0
            fHackDetectedRT = -999.0
        elseif Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerHk, kPiperHk)
            StartTimer(1.2, iTimerPlayerHack)
        elseif fHackDetectedRT > 0.0
            fHackDetectedRT = -999.0
            iHeartbeatCounter = 0
            EmitSnapshot("player_hacking")
        endif
    elseif aiTimerID == iTimerPlayerMod
        Actor kPlayerMd = Game.GetPlayer()
        Actor kPiperMd = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerMd, kPiperMd)
            StartTimer(1.5, iTimerPlayerMod)
        else
            iHeartbeatCounter = 0
            EmitSnapshot("player_workbench_modding")
        endif
    elseif aiTimerID == iTimerAllyHealed
        Actor kPlayerAH = Game.GetPlayer()
        Actor kPiperAH = GetPiperActor()
        if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerAH, kPiperAH)
            StartTimer(1.2, iTimerAllyHealed)
        else
            iHeartbeatCounter = 0
            EmitSnapshot("ally_healed")
        endif
    elseif aiTimerID == iTimerAllyHurt
        Actor kPlayerAD = Game.GetPlayer()
        Actor kPiperAD = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerAD, kPiperAD)
            iHeartbeatCounter = 0
            EmitSnapshot("ally_hurt")
        endif
    elseif aiTimerID == iTimerPlayerSneak
        Actor kPlayerSn = Game.GetPlayer()
        Actor kPiperSn = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerSn, kPiperSn) && kPlayerSn != None && kPlayerSn.IsSneaking()
            iHeartbeatCounter = 0
            EmitSnapshot("player_sneak_start")
        endif
    elseif aiTimerID == iTimerPlayerPA
        Actor kPlayerPA = Game.GetPlayer()
        Actor kPiperPA = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerPA, kPiperPA)
            iHeartbeatCounter = 0
            EmitSnapshot("player_power_armor_change")
        endif
    elseif aiTimerID == iTimerPlayerEncumb
        Actor kPlayerEn = Game.GetPlayer()
        Actor kPiperEn = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerEn, kPiperEn) && kPlayerEn != None && kPlayerEn.IsOverEncumbered()
            iHeartbeatCounter = 0
            EmitSnapshot("player_overencumbered")
        endif
    elseif aiTimerID == iTimerPlayerTrespass
        Actor kPlayerTr = Game.GetPlayer()
        Actor kPiperTr = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerTr, kPiperTr) && kPlayerTr != None && kPlayerTr.IsTrespassing()
            iHeartbeatCounter = 0
            EmitSnapshot("player_trespassing")
        endif
    elseif aiTimerID == iTimerPlayerRadio
        Actor kPlayerRd = Game.GetPlayer()
        Actor kPiperRd = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerRd, kPiperRd) && Game.IsPlayerRadioOn()
            iHeartbeatCounter = 0
            EmitSnapshot("player_radio_changed")
        endif
    elseif aiTimerID == iTimerLocCleared
        Actor kPlayerLC = Game.GetPlayer()
        Actor kPiperLC = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerLC, kPiperLC)
            iHeartbeatCounter = 0
            EmitSnapshot("location_cleared")
        endif
    elseif aiTimerID == iTimerPlayerFall
        Actor kPlayerFl = Game.GetPlayer()
        Actor kPiperFl = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerFl, kPiperFl)
            iHeartbeatCounter = 0
            EmitSnapshot("player_fall_damage")
        endif
    elseif aiTimerID == iTimerPlayerVert
        Actor kPlayerVt = Game.GetPlayer()
        Actor kPiperVt = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerVt, kPiperVt)
            iHeartbeatCounter = 0
            EmitSnapshot("player_vertibird")
        endif
    elseif aiTimerID == iTimerPlayerCripple
        Actor kPlayerCr = Game.GetPlayer()
        Actor kPiperCr = GetPiperActor()
        if !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerCr, kPiperCr)
            iHeartbeatCounter = 0
            EmitSnapshot("player_crippled")
        endif
    elseif aiTimerID == iTimerLocArrived
        Actor kPlayerLA = Game.GetPlayer()
        Actor kPiperLA = GetPiperActor()
        float fNowLAT = Utility.GetCurrentRealTime()
        bool bOurAILipLA = bWasAILipSyncing || (bOurSayStarted && fLastOurSayCallRT > 0.0 && fNowLAT >= fLastOurSayCallRT && (fNowLAT - fLastOurSayCallRT) < 0.35)
        if kPlayerLA != None && kPiperLA != None && !kPlayerLA.IsInCombat()
            if kPiperLA.IsTalking() && !bOurAILipLA
                ; Vanilla Piper already delivered a native location arrival line — skip AI duplicate, but still sync telemetry!
                fLocChangeDetectedRT = -999.0
                EmitSnapshot("telemetry_sync")
            elseif Utility.IsInMenuMode()
                if fLocChangeDetectedRT > 0.0 && (fNowLAT - fLocChangeDetectedRT) < 15.0
                    StartTimer(1.8, iTimerLocArrived)
                else
                    fLocChangeDetectedRT = -999.0
                    EmitSnapshot("telemetry_sync")
                endif
            elseif !IsVanillaDialogueActive(kPlayerLA, kPiperLA)
                fLocChangeDetectedRT = -999.0
                fLastLocArrivedRT = fNowLAT
                iHeartbeatCounter = 0
                EmitSnapshot("location_arrived")
            endif
        endif
    elseif aiTimerID == iTimerQuestProg
        Actor kPlayerQP = Game.GetPlayer()
        Actor kPiperQP = GetPiperActor()
        if kPlayerQP != None && kPiperQP != None && !kPlayerQP.IsInCombat()
            if Utility.IsInMenuMode() || IsVanillaDialogueActive(kPlayerQP, kPiperQP)
                if (Utility.GetCurrentRealTime() - fLastQuestProgRT) < 16.0
                    StartTimer(2.0, iTimerQuestProg)
                endif
            else
                iHeartbeatCounter = 0
                EmitSnapshot("quest_progress")
            endif
        endif
    elseif aiTimerID == iTimerCombatEnd
        Actor kPlayerCE = Game.GetPlayer()
        Actor kPiperCE = GetPiperActor()
        float fNowCE = Utility.GetCurrentRealTime()
        if kPlayerCE == None || kPiperCE == None || kPlayerCE.IsInCombat() || kPiperCE.IsInCombat() || fCombatEndPendingRT <= 0.0 || fNowCE < fCombatEndPendingRT || (fNowCE - fCombatEndPendingRT) > 15.0
            fCombatEndPendingRT = -999.0
        elseif Utility.IsInMenuMode()
            StartTimer(0.75, iTimerCombatEnd)
        elseif GetSceneBlockingReason(kPiperCE, kPlayerCE) == ""
            fCombatEndPendingRT = -999.0
            fLastCombatEndRT = fNowCE
            iHeartbeatCounter = 0
            sLastEvSrc = "timer_combat_end"
            fLastEvDetectRT = fNowCE
            EmitSnapshot("combat_end")
        else
            StartTimer(0.75, iTimerCombatEnd)
        endif
    elseif aiTimerID == iTimerWeatherChanged
        Actor kPlayerWC = Game.GetPlayer()
        Actor kPiperWC = GetPiperActor()
        if kPlayerWC != None && kPiperWC != None && !kPlayerWC.IsInCombat() && !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerWC, kPiperWC)
            iHeartbeatCounter = 0
            sLastEvSrc = "timer_weather_changed"
            fLastEvDetectRT = Utility.GetCurrentRealTime()
            EmitSnapshot("weather_changed")
        endif
    elseif aiTimerID == iTimerEnvShift
        Actor kPlayerES = Game.GetPlayer()
        Actor kPiperES = GetPiperActor()
        if kPlayerES != None && kPiperES != None && !kPlayerES.IsInCombat() && !Utility.IsInMenuMode() && !IsVanillaDialogueActive(kPlayerES, kPiperES)
            iHeartbeatCounter = 0
            sLastEvSrc = "timer_env_shift"
            fLastEvDetectRT = Utility.GetCurrentRealTime()
            EmitSnapshot("environment_shift")
        endif
    elseif aiTimerID == iTimerLipSync
        if IsDedicatedVoiceDriverActive()
            CancelTimer(iTimerLipFallback)
            CancelTimer(iTimerLipFallback2)
            return
        endif
        Actor kPlayerL = Game.GetPlayer()
        Actor kPiperL = GetPiperActor()
        if kPlayerL != None && kPiperL != None
            PollAILipSync(kPlayerL, kPiperL, true)
        endif
        float fNowLipT = Utility.GetCurrentRealTime()
        fLastLipPollRT = fNowLipT
        bool bMenuLip = Utility.IsInMenuMode()
        bool bMenuExitSync = false
        if bMenuLip
            bWasInMenu = true
        elseif bWasInMenu
            bWasInMenu = false
            bMenuExitSync = true
        endif
        if bWasAILipSyncing || bOurSayStarted
            StartTimer(0.10, iTimerLipSync)
        elseif fLastReactiveEmitRT > 0.0 && fNowLipT >= fLastReactiveEmitRT && (fNowLipT - fLastReactiveEmitRT) < 15.0
            StartTimer(0.11, iTimerLipSync)
        else
            StartTimer(0.18, iTimerLipSync)
        endif
        if bMenuExitSync
            EmitSnapshot("telemetry_sync", true)
        endif
    elseif aiTimerID == iTimerLipFallback
        Actor kPiperF = GetPiperActor()
        if kPiperF != None && kPiperF.IsTalking()
            float fNowF = Utility.GetCurrentRealTime()
            if bOurSayStarted && !bSayAckLoggedForCurrent && fLastOurSayCallRT > 0.0 && fNowF >= fLastOurSayCallRT
                float fElF = fNowF - fLastOurSayCallRT
                if fElF >= 0.26 && fElF <= 4.50
                    bSayAckLoggedForCurrent = true
                    bWasAILipSyncing = true
                    Debug.OpenUserLog("PiperCompanionBridge")
                    Debug.TraceUser("PiperCompanionBridge", "[PIPER_SAY_ACK] slot=" + iLipSlotIndex + " seq=" + iOurSaySeq + " rt=" + fNowF)
                endif
            endif
        endif
    elseif aiTimerID == iTimerLipFallback2
        Actor kPiperF2 = GetPiperActor()
        float fNowF2 = Utility.GetCurrentRealTime()
        if kPiperF2 != None && kPiperF2.IsTalking()
            if bOurSayStarted && !bSayAckLoggedForCurrent && fLastOurSayCallRT > 0.0 && fNowF2 >= fLastOurSayCallRT
                float fElF2 = fNowF2 - fLastOurSayCallRT
                if fElF2 >= 0.26 && fElF2 <= 4.50
                    bSayAckLoggedForCurrent = true
                    bWasAILipSyncing = true
                    Debug.OpenUserLog("PiperCompanionBridge")
                    Debug.TraceUser("PiperCompanionBridge", "[PIPER_SAY_ACK] slot=" + iLipSlotIndex + " seq=" + iOurSaySeq + " rt=" + fNowF2)
                endif
            endif
        endif
    elseif aiTimerID == iTimerLoop
        float fLoopStartRT = Utility.GetCurrentRealTime()
        bool bLoopHadMenu = Utility.IsInMenuMode() || bWasInMenu
        Actor kPlayer = Game.GetPlayer()
        Actor kPiper = GetPiperActor()
        float fNextLoopInterval = 3.0
        if kPlayer != None && kPiper != None
            if iSensorEventsVersion < 213 || !bQuestArraysReady
                RegisterAllGameplayEvents(kPlayer, kPiper)
            endif
            bool bPlayerInCombatTick = kPlayer.IsInCombat()
            if !bPlayerInCombatTick
                iRadRegTick += 1
                if iRadRegTick == 1 || iRadRegTick >= 10
                    RegisterForRadiationDamageEvent(kPlayer)
                    if iRadRegTick >= 10
                        iRadRegTick = 0
                    endif
                endif
            endif
            int iTelLoc = 0
            Location kTelLoc = kPlayer.GetCurrentLocation()
            if kTelLoc != None
                iTelLoc = kTelLoc.GetFormID()
            endif
            int iTelCell = 0
            bool bCurInterior = bCachedInterior
            Cell kTelCell = kPlayer.GetParentCell()
            if kTelCell != None
                iTelCell = kTelCell.GetFormID()
                bCurInterior = kTelCell.IsInterior()
            endif
            bool bMenuLoop = Utility.IsInMenuMode()
            bool bNeedMenuExitSync = false
            if bMenuLoop
                bWasInMenu = true
                bLoopHadMenu = true
            elseif bWasInMenu
                bWasInMenu = false
                bNeedMenuExitSync = true
            endif
            float fNowTel = Utility.GetCurrentRealTime()
            bool bSpeechBusy = IsSpeechWindowBusy(fNowTel)
            if bNeedMenuExitSync
                EmitSnapshot("telemetry_sync", true)
            elseif iTelLoc != iLastTelemetryLocFID || iTelCell != iLastTelemetryCellFID || (!bSpeechBusy && (!bHasCachedWorldMeta || (!bPlayerInCombatTick && (fLastTelemetrySyncRT <= 0.0 || fNowTel < fLastTelemetrySyncRT || (fNowTel - fLastTelemetrySyncRT) >= 24.0))))
                EmitSnapshot("telemetry_sync")
            elseif fLastSnapshotEmitRT <= 0.0 || fNowTel < fLastSnapshotEmitRT || (fNowTel - fLastSnapshotEmitRT) >= 45.0
                EmitSnapshot("telemetry_sync", true)
            endif
            CooperativeLipPoll(kPlayer, kPiper)
            bool bActive = IsPiperActiveCompanion(kPlayer, kPiper)
            if bActive
                bool bNowCombat = bPlayerInCombatTick || kPiper.IsInCombat() || kPiper.GetCombatState() != 0
                bool bVanillaBusy = IsVanillaDialogueActive(kPlayer, kPiper)
                string sSceneReason = GetSceneBlockingReason(kPiper, kPlayer)
                bool bSceneBusy = (sSceneReason != "")
                bLastVanillaBusy = bVanillaBusy
                bCachedPiperActive = true
                if !bSpeechBusy && (fLastPartyRefreshRT <= 0.0 || fNowTel < fLastPartyRefreshRT || (fNowTel - fLastPartyRefreshRT) >= 12.0)
                    RefreshPartyCompanions(kPlayer, kPiper)
                endif
                CooperativeLipPoll(kPlayer, kPiper)
                CheckPartyCompanionsHealthAndHealing(kPlayer, kPiper, bVanillaBusy)

                if !bNowCombat && !Utility.IsInMenuMode()
                    if bVanillaBusy
                        Actor kDlgTgt = kPlayer.GetDialogueTarget()
                        if kDlgTgt != None && kDlgTgt != kPiper
                            RegisterDynamicQuestFromActor(kDlgTgt)
                        endif
                    endif
                    if !bCompletedBaselineReady
                        SeedCompletedQuestsBaseline(kPlayer)
                    elseif HasPendingCompletedQuestFast()
                        CheckNewlyCompletedQuests(kPlayer)
                    endif
                    if !bSpeechBusy
                        iQuestPollTick += 1
                        if iQuestPollTick >= 8 || sCachedQuestsJson == ""
                            iQuestPollTick = 0
                            PollQuestProgression(kPlayer, kPiper, bVanillaBusy)
                        endif
                    endif
                endif
                CooperativeLipPoll(kPlayer, kPiper)

                bool bIntTransition = false
                if iLastArrivedCellFID == 0 && iTelCell != 0
                    iLastArrivedCellFID = iTelCell
                    bLastArrivedInterior = bCurInterior
                elseif iTelCell != 0 && iTelCell != iLastArrivedCellFID
                    if bCurInterior != bLastArrivedInterior
                        bIntTransition = true
                    endif
                    iLastArrivedCellFID = iTelCell
                    bLastArrivedInterior = bCurInterior
                endif

                Location kCurLoc = kPlayer.GetCurrentLocation()
                int iCurLoc = 0
                bool bCurCleared = false
                if kCurLoc != None
                    iCurLoc = kCurLoc.GetFormID()
                    bCurCleared = kCurLoc.IsCleared()
                endif
                if (iCurLoc != 0 && iCurLoc != iLastLocFID) || bIntTransition
                    int iPrevKnownLoc = iLastLocFID
                    if iCurLoc != 0
                        iLastLocFID = iCurLoc
                    endif
                    bWasLocCleared = bCurCleared
                    float fNowLA = Utility.GetCurrentRealTime()
                    if (iPrevKnownLoc != 0 || bIntTransition) && !kPlayer.IsInCombat() && (fNowLA < fLastLocArrivedRT || (fNowLA - fLastLocArrivedRT) >= 22.0)
                        fLocChangeDetectedRT = fNowLA
                        StartTimer(2.0, iTimerLocArrived)
                    endif
                elseif iCurLoc != 0 && bCurCleared && !bWasLocCleared
                    bWasLocCleared = true
                    float fNowLC = Utility.GetCurrentRealTime()
                    if !bVanillaBusy && (fNowLC < fLastLocClearedRT || (fNowLC - fLastLocClearedRT) >= 25.0)
                        fLastLocClearedRT = fNowLC
                        StartTimer(1.5, iTimerLocCleared)
                    endif
                endif

                if !bNowCombat
                    int iLocksNow = Game.QueryStat("Locks Picked")
                    if iLastLocksPicked >= 0 && iLocksNow > iLastLocksPicked
                        iLastLocksPicked = iLocksNow
                        float fNowLk = Utility.GetCurrentRealTime()
                        if fNowLk < fLastPlayerLockRT || (fNowLk - fLastPlayerLockRT) >= 10.0
                            fLastPlayerLockRT = fNowLk
                            fLockDetectedRT = fNowLk
                            StartTimer(1.1, iTimerPlayerLock)
                        endif
                    else
                        iLastLocksPicked = iLocksNow
                    endif

                    int iHacksNow = Game.QueryStat("Computers Hacked")
                    if iLastComputersHacked >= 0 && iHacksNow > iLastComputersHacked
                        iLastComputersHacked = iHacksNow
                        float fNowHk = Utility.GetCurrentRealTime()
                        if fNowHk < fLastPlayerHackRT || (fNowHk - fLastPlayerHackRT) >= 10.0
                            fLastPlayerHackRT = fNowHk
                            fHackDetectedRT = fNowHk
                            StartTimer(1.1, iTimerPlayerHack)
                        endif
                    else
                        iLastComputersHacked = iHacksNow
                    endif

                    int iModsNow = GetTotalCraftedCount()
                    if iLastModsCrafted >= 0 && iModsNow > iLastModsCrafted && !Utility.IsInMenuMode()
                        iLastModsCrafted = iModsNow
                        iSitModsBaseline = iModsNow
                        float fNowMd = Utility.GetCurrentRealTime()
                        if fNowMd < fLastPlayerModRT || (fNowMd - fLastPlayerModRT) >= 15.0
                            fLastPlayerModRT = fNowMd
                            StartTimer(1.0, iTimerPlayerMod)
                        endif
                    elseif iLastModsCrafted < 0
                        iLastModsCrafted = iModsNow
                    endif

                    ; Power Armor state change sense
                    bool bCurPA = kPlayer.IsInPowerArmor()
                    if bCurPA != bWasInPowerArmor
                        bWasInPowerArmor = bCurPA
                        float fNowPA = Utility.GetCurrentRealTime()
                        if !bVanillaBusy && (fNowPA < fLastPlayerPART || (fNowPA - fLastPlayerPART) >= 18.0)
                            fLastPlayerPART = fNowPA
                            StartTimer(1.4, iTimerPlayerPA)
                        endif
                    endif

                    ; Over-encumbered sense
                    bool bCurEnc = kPlayer.IsOverEncumbered()
                    if bCurEnc && !bWasOverEncumbered
                        bWasOverEncumbered = true
                        float fNowEn = Utility.GetCurrentRealTime()
                        if !bVanillaBusy && (fNowEn < fLastPlayerEncumbRT || (fNowEn - fLastPlayerEncumbRT) >= 40.0)
                            fLastPlayerEncumbRT = fNowEn
                            StartTimer(1.5, iTimerPlayerEncumb)
                        endif
                    elseif !bCurEnc
                        bWasOverEncumbered = false
                    endif

                    ; Trespassing sense
                    bool bCurTresp = kPlayer.IsTrespassing()
                    if bCurTresp && !bWasTrespassing
                        bWasTrespassing = true
                        float fNowTr = Utility.GetCurrentRealTime()
                        if !bVanillaBusy && (fNowTr < fLastPlayerTrespassRT || (fNowTr - fLastPlayerTrespassRT) >= 40.0)
                            fLastPlayerTrespassRT = fNowTr
                            StartTimer(1.5, iTimerPlayerTrespass)
                        endif
                    elseif !bCurTresp
                        bWasTrespassing = false
                    endif

                    ; Pip-Boy Radio station sense
                    bool bCurRadio = Game.IsPlayerRadioOn()
                    int iCurFreq = 0
                    if bCurRadio
                        iCurFreq = (Game.GetPlayerRadioFrequency() * 10.0) as int
                    endif
                    if bCurRadio && (!bWasRadioOn || (iCurFreq != iLastRadioFreq && iCurFreq > 0))
                        bWasRadioOn = true
                        iLastRadioFreq = iCurFreq
                        float fNowRad = Utility.GetCurrentRealTime()
                        if !bVanillaBusy && (fNowRad < fLastPlayerRadioRT || (fNowRad - fLastPlayerRadioRT) >= 30.0)
                            fLastPlayerRadioRT = fNowRad
                            StartTimer(2.0, iTimerPlayerRadio)
                        endif
                    elseif !bCurRadio
                        bWasRadioOn = false
                    endif

                    float fNowGT = Utility.GetCurrentGameTime()
                    if fLastGameTime > 0.0
                        float fHoursPassed = (fNowGT - fLastGameTime) * 24.0
                        float fNowWT = Utility.GetCurrentRealTime()
                        if fHoursPassed >= 1.15 && iCurLoc == iPrevTickLoc && (fNowWT < fLastPlayerSleepRT || (fNowWT - fLastPlayerSleepRT) > 12.0)
                            if fNowWT < fLastPlayerWaitRT || (fNowWT - fLastPlayerWaitRT) >= 20.0
                                fLastPlayerWaitRT = fNowWT
                                iLastSleepWaitHours = (fHoursPassed + 0.5) as int
                                if !bVanillaBusy
                                    EmitSnapshot("player_wait")
                                endif
                            endif
                        endif
                    endif
                    fLastGameTime = fNowGT
                    iPrevTickLoc = iCurLoc

                    Weapon kCurPWeap = kPiper.GetEquippedWeapon()
                    if kCurPWeap != None
                        int iCurPWFID = kCurPWeap.GetFormID()
                        if iLastPiperWeapFID != 0 && iCurPWFID != iLastPiperWeapFID
                            iLastPiperWeapFID = iCurPWFID
                            iLastGivenItemFID = iCurPWFID
                            sLastGivenItemKind = "weapon"
                            StartTimer(1.4, iTimerItemGiven)
                        else
                            iLastPiperWeapFID = iCurPWFID
                        endif
                    endif

                    int iCurRads = GetPlayerRads(kPlayer)
                    if (iCurRads - iLastPlayerRads) >= 12
                        float fNowRd = Utility.GetCurrentRealTime()
                        if fNowRd < fLastPlayerRadsRT || (fNowRd - fLastPlayerRadsRT) >= 22.0
                            fLastPlayerRadsRT = fNowRd
                            StartTimer(1.2, iTimerPlayerRads)
                        endif
                    endif
                    iLastPlayerRads = iCurRads

                    if !Utility.IsInMenuMode() && bHasCachedWorldMeta
                        if !bCurInterior
                            Weather kCurW = Weather.GetCurrentWeather()
                            int iWFID = 0
                            int iWCls = 0
                            if kCurW != None
                                iWFID = kCurW.GetFormID()
                                iWCls = kCurW.GetClassification()
                            endif
                            if iLastSeenWthrClass < 0
                                iLastSeenWthrClass = iWCls
                                iLastSeenWthrFID = iWFID
                            elseif iWCls != iLastSeenWthrClass || (iWFID != iLastSeenWthrFID && (iWCls >= 1 || iLastSeenWthrClass >= 1))
                                iLastSeenWthrClass = iWCls
                                iLastSeenWthrFID = iWFID
                                float fNowW = Utility.GetCurrentRealTime()
                                if !bVanillaBusy && (fLastWeatherEvtRT <= 0.0 || fNowW < fLastWeatherEvtRT || (fNowW - fLastWeatherEvtRT) >= 40.0)
                                    fLastWeatherEvtRT = fNowW
                                    StartTimer(1.5, iTimerWeatherChanged)
                                endif
                            else
                                iLastSeenWthrFID = iWFID
                            endif
                        endif

                        float fGTNow = Utility.GetCurrentGameTime()
                        int iHrNow = ((fGTNow - (fGTNow as int)) * 24.0) as int
                        int iPeriod = 0
                        if iHrNow >= 5 && iHrNow < 8
                            iPeriod = 1
                        elseif iHrNow >= 8 && iHrNow < 17
                            iPeriod = 2
                        elseif iHrNow >= 17 && iHrNow < 21
                            iPeriod = 3
                        endif
                        if iLastTimePeriod < 0
                            iLastTimePeriod = iPeriod
                        elseif iPeriod != iLastTimePeriod
                            iLastTimePeriod = iPeriod
                            float fNowES = Utility.GetCurrentRealTime()
                            if !bVanillaBusy && (fLastEnvShiftRT <= 0.0 || fNowES < fLastEnvShiftRT || (fNowES - fLastEnvShiftRT) >= 40.0)
                                fLastEnvShiftRT = fNowES
                                sEnvShiftKind = "time_of_day"
                                StartTimer(1.5, iTimerEnvShift)
                            endif
                        endif

                        int iCurLight = kPlayer.GetLightLevel() as int
                        if iCurLight < 28 && !bWasDarkPlace && (bCurInterior || iPeriod == 0)
                            bWasDarkPlace = true
                            float fNowDL = Utility.GetCurrentRealTime()
                            if !bVanillaBusy && (fLastEnvShiftRT <= 0.0 || fNowDL < fLastEnvShiftRT || (fNowDL - fLastEnvShiftRT) >= 40.0)
                                fLastEnvShiftRT = fNowDL
                                sEnvShiftKind = "darkness"
                                StartTimer(1.5, iTimerEnvShift)
                            endif
                        elseif iCurLight >= 42 && bWasDarkPlace
                            bWasDarkPlace = false
                        endif
                    endif
                endif

                int iCurPHP = (kPlayer.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
                if iCurPHP < 48 && (iLastPlayerHP - iCurPHP) >= 18 && !bVanillaBusy
                    float fNowPH = Utility.GetCurrentRealTime()
                    if fNowPH < fLastPlayerHurtRT || (fNowPH - fLastPlayerHurtRT) >= 22.0
                        fLastPlayerHurtRT = fNowPH
                        EmitSnapshot("player_hurt")
                    endif
                endif
                iLastPlayerHP = iCurPHP

                if !bNowCombat
                    float fCurAff = GetPiperAffinity(kPiper) as float
                    if fLastAffinityVal > -9000.0 && Math.Abs(fCurAff - fLastAffinityVal) >= 10.0
                        float fDelta = fCurAff - fLastAffinityVal
                        fLastAffinityVal = fCurAff
                        float fNowA = Utility.GetCurrentRealTime()
                        if !bVanillaBusy && (fNowA < fLastAffinityBarkRT || (fNowA - fLastAffinityBarkRT) >= 18.0)
                            fLastAffinityBarkRT = fNowA
                            if fDelta >= 30.0
                                EmitSnapshot("affinity_love")
                            elseif fDelta > 0.0
                                EmitSnapshot("affinity_like")
                            elseif fDelta <= -35.0
                                EmitSnapshot("affinity_hate")
                            else
                                EmitSnapshot("affinity_dislike")
                            endif
                        endif
                    else
                        fLastAffinityVal = fCurAff
                    endif
                    bool bCurGab = GetPlayerHasGiftOfGab(kPlayer)
                    bool bCurRom = GetPiperIsRomantic(kPiper)
                    if !bBondFlagsSeeded
                        bLastGiftOfGab = bCurGab
                        bLastRomantic = bCurRom
                        bBondFlagsSeeded = true
                    elseif (bCurGab && !bLastGiftOfGab) || (bCurRom && !bLastRomantic)
                        bLastGiftOfGab = bCurGab
                        bLastRomantic = bCurRom
                        bCachedGiftOfGab = bCurGab
                        bCachedPiperRomantic = bCurRom
                        if !bVanillaBusy
                            sLastEvSrc = "bond_milestone"
                            fLastEvDetectRT = Utility.GetCurrentRealTime()
                            EmitSnapshot("affinity_max_perk")
                        endif
                    endif
                endif

                bool bNowBleed = kPiper.IsBleedingOut()

                if bNowCombat
                    ClearCompanionLookAtIfActive(kPiper)
                    fNextLoopInterval = 1.0
                elseif !kPiper.IsTalking()
                    kPiper.SetRestrained(false)
                endif

                int iKillsNow = GetTotalKillsCount()
                bool bPlayerKillStatIncreased = (iLastTotalKills >= 0 && iKillsNow > iLastTotalKills)
                iLastTotalKills = iKillsNow

                bool bKillDetected = false
                Actor kDeadVictim = None
                int iWhichTarget = 0
                if kTrackedEnemy1 != None && kTrackedEnemy1.IsDead()
                    bKillDetected = true
                    kDeadVictim = kTrackedEnemy1
                    iWhichTarget = 1
                    kTrackedEnemy1 = None
                endif
                if kTrackedEnemy2 != None && kTrackedEnemy2.IsDead()
                    bKillDetected = true
                    if kDeadVictim == None
                        kDeadVictim = kTrackedEnemy2
                        iWhichTarget = 2
                    endif
                    kTrackedEnemy2 = None
                endif
                if kTrackedEnemy3 != None && kTrackedEnemy3.IsDead()
                    bKillDetected = true
                    if kDeadVictim == None
                        kDeadVictim = kTrackedEnemy3
                        iWhichTarget = 3
                    endif
                    kTrackedEnemy3 = None
                endif

                if bPlayerKillStatIncreased && !bKillDetected
                    bKillDetected = true
                    bool bAnyPartnerActiveKL = (kPiper.IsInCombat() || kPiper.IsWeaponDrawn() || kPartyComp1 != None || kPartyComp2 != None || kPartyComp3 != None || kPartyComp4 != None)
                    if bAnyPartnerActiveKL || (!kPlayer.IsWeaponDrawn() && !kPlayer.IsInCombat())
                        sLastKillerRole = "team"
                        iLastKillerFID = 0
                    else
                        sLastKillerRole = "player"
                        iLastKillerFID = 20
                    endif
                endif

                if kDeadVictim != None
                    kLastKilledEnemy = kDeadVictim
                    ActorBase kDVBase = kDeadVictim.GetActorBase()
                    if kDVBase != None
                        iLastKilledEnemyFID = kDVBase.GetFormID()
                    endif
                    Race kDVRace = kDeadVictim.GetRace()
                    if kDVRace != None
                        iLastKilledEnemyRaceFID = kDVRace.GetFormID()
                    endif
                    sLastKilledEnemyFaction = DetectActorFactionTag(kDeadVictim)
                    bLastKilledEnemyPA = kDeadVictim.IsInPowerArmor()
                    Weapon kDVWeap = kDeadVictim.GetEquippedWeapon()
                    if kDVWeap != None
                        iLastKilledEnemyWeapFID = kDVWeap.GetFormID()
                    else
                        iLastKilledEnemyWeapFID = 0
                    endif
                    if bNowCombat
                        if iLastKilledEnemyFID != 0
                            iLastCombatEnemyFID = iLastKilledEnemyFID
                        endif
                        if iLastKilledEnemyRaceFID != 0
                            iLastCombatEnemyRaceFID = iLastKilledEnemyRaceFID
                        endif
                        sLastCombatEnemyFaction = sLastKilledEnemyFaction
                        bLastCombatEnemyPA = bLastKilledEnemyPA
                        iLastCombatEnemyWeapFID = iLastKilledEnemyWeapFID
                    endif
                    Actor kEngineKiller = kDeadVictim.GetKiller()
                    if kEngineKiller == kPlayer
                        if kPlayer.IsWeaponDrawn() || kPlayer.IsInCombat()
                            sLastKillerRole = "player"
                            iLastKillerFID = 20
                        else
                            sLastKillerRole = "team"
                            iLastKillerFID = 0
                        endif
                    elseif kEngineKiller == kPiper
                        sLastKillerRole = "piper"
                        iLastKillerFID = 0x00002F1E
                    elseif kEngineKiller != None && (IsPartyCompanionActor(kEngineKiller) || CheckCandidateIsCompanion(kEngineKiller, kPlayer, kPiper)) && kPlayer.GetDistance(kEngineKiller) <= 2400.0
                        AddOrRefreshPartySlot(kEngineKiller, kPlayer, kPiper)
                        sLastKillerRole = "ally"
                        ActorBase kKB = kEngineKiller.GetActorBase()
                        if kKB != None
                            iLastKillerFID = kKB.GetFormID()
                        else
                            iLastKillerFID = 0
                        endif
                    elseif kEngineKiller != None && kEngineKiller != kPlayer && kEngineKiller != kPiper
                        if bPlayerKillStatIncreased
                            sLastKillerRole = "team"
                            iLastKillerFID = 0
                        else
                            bKillDetected = false
                        endif
                    elseif iWhichTarget == 3 && kPartyComp1 != None && !kPartyComp1.IsDead() && CheckCandidateIsCompanion(kPartyComp1, kPlayer, kPiper)
                        sLastKillerRole = "ally"
                        ActorBase kPB1 = kPartyComp1.GetActorBase()
                        if kPB1 != None
                            iLastKillerFID = kPB1.GetFormID()
                        else
                            iLastKillerFID = 0
                        endif
                    elseif iWhichTarget == 2
                        sLastKillerRole = "piper"
                        iLastKillerFID = 0x00002F1E
                    else
                        bool bPartnerBusyDV = (kPiper.IsInCombat() || kPiper.IsWeaponDrawn() || kPartyComp1 != None || kPartyComp2 != None || kPartyComp3 != None || kPartyComp4 != None)
                        if bPartnerBusyDV || (!kPlayer.IsWeaponDrawn() && !kPlayer.IsInCombat())
                            sLastKillerRole = "team"
                            iLastKillerFID = 0
                        else
                            sLastKillerRole = "player"
                            iLastKillerFID = 20
                        endif
                    endif
                endif

                Actor kCurTarget1 = kPlayer.GetCombatTarget()
                if kCurTarget1 != None && !kCurTarget1.IsDead()
                    kTrackedEnemy1 = kCurTarget1
                endif
                Actor kCurTarget2 = kPiper.GetCombatTarget()
                if kCurTarget2 != None && !kCurTarget2.IsDead()
                    kTrackedEnemy2 = kCurTarget2
                endif
                Actor kCurPartyTarget = None
                if kPartyComp1 != None && !kPartyComp1.IsDead()
                    kCurPartyTarget = kPartyComp1.GetCombatTarget()
                endif
                if (kCurPartyTarget == None || kCurPartyTarget.IsDead()) && kPartyComp2 != None && !kPartyComp2.IsDead()
                    kCurPartyTarget = kPartyComp2.GetCombatTarget()
                endif
                if (kCurPartyTarget == None || kCurPartyTarget.IsDead()) && kPartyComp3 != None && !kPartyComp3.IsDead()
                    kCurPartyTarget = kPartyComp3.GetCombatTarget()
                endif
                if (kCurPartyTarget == None || kCurPartyTarget.IsDead()) && kPartyComp4 != None && !kPartyComp4.IsDead()
                    kCurPartyTarget = kPartyComp4.GetCombatTarget()
                endif
                if kCurPartyTarget != None && !kCurPartyTarget.IsDead()
                    kTrackedEnemy3 = kCurPartyTarget
                endif
                if kCurTarget2 != None && !kCurTarget2.IsDead()
                    RecordCombatEnemyMeta(kCurTarget2)
                elseif kCurPartyTarget != None && !kCurPartyTarget.IsDead()
                    RecordCombatEnemyMeta(kCurPartyTarget)
                elseif kCurTarget1 != None && !kCurTarget1.IsDead()
                    RecordCombatEnemyMeta(kCurTarget1)
                endif

                float fNowC = Utility.GetCurrentRealTime()
                bool bFiredCombatBark = false
                if bKillDetected
                    if bSceneBusy
                        EmitDiag("combat_kill", "loop_kill", "skipped", "scene:" + sSceneReason, 0.0, kPiper.IsTalking(), bNowCombat)
                    elseif fLastCombatKillRT > 0.0 && fNowC >= fLastCombatKillRT && (fNowC - fLastCombatKillRT) < 3.5
                        EmitDiag("combat_kill", "loop_kill", "skipped", "cooldown_3.5s", fNowC - fLastCombatKillRT, kPiper.IsTalking(), bNowCombat)
                    elseif fLastCombatStartRT > 0.0 && fNowC >= fLastCombatStartRT && (fNowC - fLastCombatStartRT) < 1.5
                        EmitDiag("combat_kill", "loop_kill", "skipped", "post_combat_start_1.5s", fNowC - fLastCombatStartRT, kPiper.IsTalking(), bNowCombat)
                    else
                        fLastCombatKillRT = fNowC
                        bFiredCombatBark = true
                        if kDeadVictim != None
                            sLastEvSrc = "loop_kill_tracked"
                        else
                            sLastEvSrc = "loop_kill_stat"
                        endif
                        fLastEvDetectRT = fNowC
                        EmitSnapshot("combat_kill")
                    endif
                endif

                if !IsDedicatedVoiceDriverActive() && IsCompanionInSpeechRange(kPiper, kPlayer, 3200.0)
                    if fLastLipPollRT <= 0.0 || fNowC < fLastLipPollRT || (fNowC - fLastLipPollRT) > 2.0
                        StartTimer(0.12, iTimerLipSync)
                    endif
                endif

                if bNowCombat && !bWasInCombat
                    bWasInCombat = true
                    fCombatEndPendingRT = -999.0
                    CancelTimer(iTimerCombatEnd)
                    iHeartbeatCounter = 0
                    if bSceneBusy
                        EmitDiag("combat_start", "loop_combat_start", "skipped", "scene:" + sSceneReason, 0.0, kPiper.IsTalking(), bNowCombat)
                    elseif bFiredCombatBark
                        EmitDiag("combat_start", "loop_combat_start", "skipped", "paired_with_kill", 0.0, kPiper.IsTalking(), bNowCombat)
                    elseif fLastCombatStartRT > 0.0 && fNowC >= fLastCombatStartRT && (fNowC - fLastCombatStartRT) < 14.0
                        EmitDiag("combat_start", "loop_combat_start", "skipped", "cooldown_14s", fNowC - fLastCombatStartRT, kPiper.IsTalking(), bNowCombat)
                    else
                        fLastCombatStartRT = fNowC
                        fLastCombatTauntRT = fNowC
                        sLastEvSrc = "loop_combat_start"
                        fLastEvDetectRT = fNowC
                        EmitSnapshot("combat_start")
                    endif
                elseif !bNowCombat && bWasInCombat
                    bWasInCombat = false
                    iLastCombatEnemyFID = 0
                    iLastCombatEnemyRaceFID = 0
                    kTrackedEnemy1 = None
                    kTrackedEnemy2 = None
                    kTrackedEnemy3 = None
                    iHeartbeatCounter = 0
                    if bSceneBusy
                        EmitDiag("combat_end", "loop_combat_end", "skipped", "scene:" + sSceneReason, 0.0, kPiper.IsTalking(), bNowCombat)
                        EmitSnapshot("telemetry_sync")
                    elseif bFiredCombatBark
                        EmitDiag("combat_end", "loop_combat_end", "skipped", "paired_with_kill", 0.0, kPiper.IsTalking(), bNowCombat)
                        EmitSnapshot("telemetry_sync")
                    elseif fLastCombatKillRT > 0.0 && fNowC >= fLastCombatKillRT && (fNowC - fLastCombatKillRT) < 3.0
                        EmitDiag("combat_end", "loop_combat_end", "skipped", "post_kill_3s", fNowC - fLastCombatKillRT, kPiper.IsTalking(), bNowCombat)
                        EmitSnapshot("telemetry_sync")
                    elseif fLastCombatEndRT > 0.0 && fNowC >= fLastCombatEndRT && (fNowC - fLastCombatEndRT) < 12.0
                        EmitDiag("combat_end", "loop_combat_end", "skipped", "cooldown_12s", fNowC - fLastCombatEndRT, kPiper.IsTalking(), bNowCombat)
                        EmitSnapshot("telemetry_sync")
                    elseif Utility.IsInMenuMode()
                        fCombatEndPendingRT = fNowC
                        StartTimer(0.75, iTimerCombatEnd)
                        EmitSnapshot("telemetry_sync")
                    else
                        fLastCombatEndRT = fNowC
                        sLastEvSrc = "loop_combat_end"
                        fLastEvDetectRT = fNowC
                        EmitSnapshot("combat_end")
                    endif
                elseif bNowBleed && !bWasBleedingOut
                    bWasBleedingOut = true
                    iHeartbeatCounter = 0
                    if !bVanillaBusy && (fNowC < fLastHurtRT || (fNowC - fLastHurtRT) >= 22.0)
                        fLastHurtRT = fNowC
                        EmitSnapshot("companion_hurt")
                    endif
                elseif !bNowBleed && bWasBleedingOut
                    bWasBleedingOut = false
                    iHeartbeatCounter = 0
                    if !bVanillaBusy
                        EmitSnapshot("companion_recovered")
                    endif
                elseif bNowCombat && bWasInCombat && !bNowBleed && !Utility.IsInMenuMode()
                    if bSceneBusy
                        EmitDiag("combat_taunt", "loop_combat_taunt", "skipped", "scene:" + sSceneReason, 0.0, kPiper.IsTalking(), bNowCombat)
                    elseif bFiredCombatBark
                        EmitDiag("combat_taunt", "loop_combat_taunt", "skipped", "paired_with_kill", 0.0, kPiper.IsTalking(), bNowCombat)
                    elseif fLastCombatTauntRT > 0.0 && fNowC >= fLastCombatTauntRT && (fNowC - fLastCombatTauntRT) < 6.0
                        EmitDiag("combat_taunt", "loop_combat_taunt", "skipped", "cooldown_6s", fNowC - fLastCombatTauntRT, kPiper.IsTalking(), bNowCombat)
                    elseif fLastCombatStartRT > 0.0 && fNowC >= fLastCombatStartRT && (fNowC - fLastCombatStartRT) < 3.5
                        EmitDiag("combat_taunt", "loop_combat_taunt", "skipped", "post_combat_start_3.5s", fNowC - fLastCombatStartRT, kPiper.IsTalking(), bNowCombat)
                    elseif fLastCombatKillRT > 0.0 && fNowC >= fLastCombatKillRT && (fNowC - fLastCombatKillRT) < 3.5
                        EmitDiag("combat_taunt", "loop_combat_taunt", "skipped", "post_kill_3.5s", fNowC - fLastCombatKillRT, kPiper.IsTalking(), bNowCombat)
                    else
                        fLastCombatTauntRT = fNowC
                        sLastEvSrc = "loop_combat_taunt"
                        fLastEvDetectRT = fNowC
                        EmitSnapshot("combat_taunt")
                    endif
                elseif !bNowCombat && !bNowBleed && !Utility.IsInMenuMode()
                    iHeartbeatCounter += 1
                    if iHeartbeatCounter >= 6
                        if bVanillaBusy
                            iHeartbeatCounter = 5
                        else
                            iHeartbeatCounter = 0
                            EmitSnapshot("heartbeat")
                        endif
                    endif
                endif
            endif
        endif
        float fLoopEndRT = Utility.GetCurrentRealTime()
        if !bLoopHadMenu && !bWasInMenu && !Utility.IsInMenuMode() && fLoopEndRT >= fLoopStartRT
            iLastLoopMs = ((fLoopEndRT - fLoopStartRT) * 1000.0) as int
        endif
        StartTimer(fNextLoopInterval, iTimerLoop)
    endif
EndEvent

Function TriggerSnapshot(string asEventName)
    Debug.OpenUserLog("PiperCompanionBridge")
    iHeartbeatCounter = 0
    EmitSnapshot(asEventName)
EndFunction

Function CommandOpenInGameChat()
    ApplyEngineRuntimeINIFixes()
    Debug.Notification("[HUD Pip-Boy Comms abierto — Escribe a Piper Wright y pulsa ENTER]")
    TriggerSnapshot("open_chat")
EndFunction

Function CommandAskWhatDoYouThink()
    Debug.Notification("[Preguntando a Piper Wright su opinión de periodista...]")
    TriggerSnapshot("what_do_you_think")
EndFunction

Function CommandTellLoreStory()
    Debug.Notification("[Piper Wright: Historias de Publick Occurrences y la Commonwealth...]")
    TriggerSnapshot("campfire")
EndFunction

Function CommandSummonPiper()
    Actor kPlayer = Game.GetPlayer()
    Actor kPiper = GetPiperActor()
    if kPlayer != None && kPiper != None
        if kPiper.IsDisabled()
            kPiper.Enable(false)
        endif
        float fAng = kPlayer.GetAngleZ()
        kPiper.MoveTo(kPlayer, 150.0 * Math.Sin(fAng), 150.0 * Math.Cos(fAng), 0.0, false)
        kPiper.MoveToNearestNavmeshLocation()
        kPiper.EvaluatePackage()
        Debug.Notification("[Piper Wright se ha acercado a tu posición — '¡Justo detrás de ti, Azul!']")
        TriggerSnapshot("follow_me")
    endif
EndFunction

string Function BoolToJson(bool abVal)
    if abVal
        return "true"
    endif
    return "false"
EndFunction

Function ProbeEnemyFactions()
    if bEnemyFactionsProbed
        return
    endif
    bEnemyFactionsProbed = true
    kFacForged = Game.GetFormFromFile(0x0013101D, "Fallout4.esm") as Faction
    kFacRaider = Game.GetFormFromFile(0x0001CBED, "Fallout4.esm") as Faction
    kFacGunner = Game.GetFormFromFile(0x00058303, "Fallout4.esm") as Faction
    kFacTriggerman = Game.GetFormFromFile(0x00083AD0, "Fallout4.esm") as Faction
    kFacCoA = Game.GetFormFromFile(0x0002FB84, "Fallout4.esm") as Faction
    kFacBoS = Game.GetFormFromFile(0x0005DE41, "Fallout4.esm") as Faction
    kFacSynth = Game.GetFormFromFile(0x00083B31, "Fallout4.esm") as Faction
    kFacInstitute = Game.GetFormFromFile(0x0005E558, "Fallout4.esm") as Faction
    kFacRailroad = Game.GetFormFromFile(0x000994F6, "Fallout4.esm") as Faction
    kFacMinutemen = Game.GetFormFromFile(0x00068043, "Fallout4.esm") as Faction
    kFacScavenger = Game.GetFormFromFile(0x000342D0, "Fallout4.esm") as Faction
    kFacScavenger2 = Game.GetFormFromFile(0x000392FA, "Fallout4.esm") as Faction
    kFacSuperMutant = Game.GetFormFromFile(0x00058305, "Fallout4.esm") as Faction
    kFacFeralGhoul = Game.GetFormFromFile(0x00077C6C, "Fallout4.esm") as Faction
EndFunction

string Function DetectActorFactionTag(Actor akAct)
    if akAct == None
        return ""
    endif
    ProbeEnemyFactions()
    if kFacForged != None && akAct.IsInFaction(kFacForged)
        return "forged"
    elseif kFacRaider != None && akAct.IsInFaction(kFacRaider)
        return "raider"
    elseif kFacGunner != None && akAct.IsInFaction(kFacGunner)
        return "gunner"
    elseif kFacTriggerman != None && akAct.IsInFaction(kFacTriggerman)
        return "triggerman"
    elseif kFacCoA != None && akAct.IsInFaction(kFacCoA)
        return "coa"
    elseif kFacBoS != None && akAct.IsInFaction(kFacBoS)
        return "bos"
    elseif kFacSynth != None && akAct.IsInFaction(kFacSynth)
        return "synth"
    elseif kFacInstitute != None && akAct.IsInFaction(kFacInstitute)
        return "institute"
    elseif kFacRailroad != None && akAct.IsInFaction(kFacRailroad)
        return "railroad"
    elseif kFacMinutemen != None && akAct.IsInFaction(kFacMinutemen)
        return "minutemen"
    elseif (kFacScavenger != None && akAct.IsInFaction(kFacScavenger)) || (kFacScavenger2 != None && akAct.IsInFaction(kFacScavenger2))
        return "scavenger"
    elseif kFacSuperMutant != None && akAct.IsInFaction(kFacSuperMutant)
        return "super_mutant"
    elseif kFacFeralGhoul != None && akAct.IsInFaction(kFacFeralGhoul)
        return "feral_ghoul"
    endif
    return ""
EndFunction

Function RecordCombatEnemyMeta(Actor akEnemy)
    if akEnemy == None
        return
    endif
    ActorBase kCEBase = akEnemy.GetActorBase()
    if kCEBase != None
        iLastCombatEnemyFID = kCEBase.GetFormID()
    endif
    Race kCERace = akEnemy.GetRace()
    if kCERace != None
        iLastCombatEnemyRaceFID = kCERace.GetFormID()
    endif
    sLastCombatEnemyFaction = DetectActorFactionTag(akEnemy)
    bLastCombatEnemyPA = akEnemy.IsInPowerArmor()
    Weapon kCEWeap = akEnemy.GetEquippedWeapon()
    if kCEWeap != None
        iLastCombatEnemyWeapFID = kCEWeap.GetFormID()
    else
        iLastCombatEnemyWeapFID = 0
    endif
EndFunction

Actor Function FindClosestLiveHostile(Actor akPlayer, Actor akPiper)
    if akPlayer == None
        return None
    endif
    Actor kCenter = akPiper
    if kCenter == None
        kCenter = akPlayer
    endif
    float fCX = kCenter.GetPositionX()
    float fCY = kCenter.GetPositionY()
    float fCZ = kCenter.GetPositionZ()
    Actor kCand = Game.FindClosestActor(fCX + 260.0, fCY, fCZ, 1400.0)
    if kCand != None && kCand != akPlayer && kCand != akPiper && !kCand.IsDead() && !kCand.IsDisabled() && !IsPartyCompanionActor(kCand) && !kCand.IsPlayerTeammate() && (kCand.IsHostileToActor(akPlayer) || kCand.IsInCombat())
        return kCand
    endif
    kCand = Game.FindClosestActor(fCX - 260.0, fCY, fCZ, 1400.0)
    if kCand != None && kCand != akPlayer && kCand != akPiper && !kCand.IsDead() && !kCand.IsDisabled() && !IsPartyCompanionActor(kCand) && !kCand.IsPlayerTeammate() && (kCand.IsHostileToActor(akPlayer) || kCand.IsInCombat())
        return kCand
    endif
    kCand = Game.FindClosestActor(fCX, fCY + 260.0, fCZ, 1400.0)
    if kCand != None && kCand != akPlayer && kCand != akPiper && !kCand.IsDead() && !kCand.IsDisabled() && !IsPartyCompanionActor(kCand) && !kCand.IsPlayerTeammate() && (kCand.IsHostileToActor(akPlayer) || kCand.IsInCombat())
        return kCand
    endif
    return None
EndFunction

string Function BuildActorJson(Actor akPlayer, Actor akPiper, Actor akOther)
    if akOther == None || akOther == akPlayer || akOther == akPiper
        return ""
    endif
    int iBaseFID = 0
    ActorBase kBase = akOther.GetActorBase()
    if kBase != None
        iBaseFID = kBase.GetFormID()
    endif
    int iRaceFID = 0
    Race kRace = akOther.GetRace()
    if kRace != None
        iRaceFID = kRace.GetFormID()
    endif
    int iDistM = (akPlayer.GetDistance(akOther) * 0.01428) as int
    bool bDead = akOther.IsDead()
    bool bCombat = akOther.IsInCombat()
    bool bHostile = akOther.IsHostileToActor(akPlayer)
    bool bTeammate = akOther.IsPlayerTeammate() || IsPartyCompanionActor(akOther)
    string sFac = DetectActorFactionTag(akOther)
    bool bOtherPA = akOther.IsInPowerArmor()
    int iOtherWeapFID = 0
    Weapon kOW = akOther.GetEquippedWeapon()
    if kOW != None
        iOtherWeapFID = kOW.GetFormID()
    endif

    return "{\"base_fid\":" + iBaseFID + ",\"race_fid\":" + iRaceFID + ",\"faction\":\"" + sFac + "\",\"power_armor\":" + BoolToJson(bOtherPA) + ",\"weap_fid\":" + iOtherWeapFID + ",\"dist_m\":" + iDistM + ",\"dead\":" + BoolToJson(bDead) + ",\"in_combat\":" + BoolToJson(bCombat) + ",\"hostile\":" + BoolToJson(bHostile) + ",\"teammate\":" + BoolToJson(bTeammate) + "}"
EndFunction

Function ProbeKnownModCompanionBases()
    if bModCompanionBasesProbed
        return
    endif
    bModCompanionBasesProbed = true
    iCachedIvyBaseFID1 = 0
    iCachedIvyBaseFID2 = 0
    iCachedJakeBaseFID = 0
    iCachedLucyBaseFID1 = 0
    iCachedLucyBaseFID2 = 0
    iCachedHeatherBaseFID1 = 0
    iCachedHeatherBaseFID2 = 0

    if Game.IsPluginInstalled("CompanionIvy.esm")
        Form kIvy1 = Game.GetFormFromFile(0x000803, "CompanionIvy.esm")
        if kIvy1 != None
            iCachedIvyBaseFID1 = kIvy1.GetFormID()
        endif
    endif
    if Game.IsPluginInstalled("CompanionIvy.esp")
        Form kIvy2 = Game.GetFormFromFile(0x000803, "CompanionIvy.esp")
        if kIvy2 != None
            iCachedIvyBaseFID2 = kIvy2.GetFormID()
        endif
    endif
    if Game.IsPluginInstalled("SS2.esm")
        Form kJake = Game.GetFormFromFile(0x00E6D0, "SS2.esm")
        if kJake != None
            iCachedJakeBaseFID = kJake.GetFormID()
        endif
    endif
    if Game.IsPluginInstalled("LucyCompanionFO4.esp")
        Form kL1 = Game.GetFormFromFile(0x000820, "LucyCompanionFO4.esp")
        if kL1 != None
            iCachedLucyBaseFID1 = kL1.GetFormID()
        endif
        Form kL2 = Game.GetFormFromFile(0x000821, "LucyCompanionFO4.esp")
        if kL2 != None
            iCachedLucyBaseFID2 = kL2.GetFormID()
        endif
    endif
    if Game.IsPluginInstalled("llamaCompanionHeatherv2.esp")
        Form kH1 = Game.GetFormFromFile(0x00AB33, "llamaCompanionHeatherv2.esp")
        if kH1 != None
            iCachedHeatherBaseFID1 = kH1.GetFormID()
        endif
    endif
    if Game.IsPluginInstalled("llamaCompanionHeather.esp")
        Form kH2 = Game.GetFormFromFile(0x00AB33, "llamaCompanionHeather.esp")
        if kH2 != None
            iCachedHeatherBaseFID2 = kH2.GetFormID()
        endif
    endif
EndFunction

string Function ResolveKnownModCompanionName(int aiBaseFID)
    if aiBaseFID == 0
        return ""
    endif
    ProbeKnownModCompanionBases()
    if (iCachedIvyBaseFID1 != 0 && aiBaseFID == iCachedIvyBaseFID1) || (iCachedIvyBaseFID2 != 0 && aiBaseFID == iCachedIvyBaseFID2)
        return "Companion Ivy"
    elseif iCachedJakeBaseFID != 0 && aiBaseFID == iCachedJakeBaseFID
        return "Jake"
    elseif (iCachedLucyBaseFID1 != 0 && aiBaseFID == iCachedLucyBaseFID1) || (iCachedLucyBaseFID2 != 0 && aiBaseFID == iCachedLucyBaseFID2)
        return "Lucy MacLean"
    elseif (iCachedHeatherBaseFID1 != 0 && aiBaseFID == iCachedHeatherBaseFID1) || (iCachedHeatherBaseFID2 != 0 && aiBaseFID == iCachedHeatherBaseFID2)
        return "Heather Casdin"
    endif
    return ""
EndFunction

string Function BuildPartyCompanionJson(Actor akPlayer, Actor akAlly)
    if akAlly == None || akAlly.IsDead() || akAlly.IsDisabled()
        return ""
    endif
    if akPlayer.GetDistance(akAlly) > 2800.0
        return ""
    endif
    int iBaseFID = 0
    ActorBase kBase = akAlly.GetActorBase()
    if kBase != None
        iBaseFID = kBase.GetFormID()
    endif
    string sKnownName = ResolveKnownModCompanionName(iBaseFID)
    int iRaceFID = 0
    Race kRace = akAlly.GetRace()
    if kRace != None
        iRaceFID = kRace.GetFormID()
    endif
    int iHP = (akAlly.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
    int iDistM = (akPlayer.GetDistance(akAlly) * 0.01428) as int
    bool bCombat = akAlly.IsInCombat()
    bool bBleed = akAlly.IsBleedingOut()
    bool bWeapDrawn = akAlly.IsWeaponDrawn()
    bool bSneak = akAlly.IsSneaking()
    bool bSprint = akAlly.IsSprinting()
    bool bPA = akAlly.IsInPowerArmor()
    bool bSit = akAlly.GetSitState() >= 3
    bool bSleep = akAlly.GetSleepState() >= 3
    bool bTalk = akAlly.IsTalking() || akAlly.IsInScene()
    bool bFavor = akAlly.IsDoingFavor()
    bool bTeam = akAlly.IsPlayerTeammate()
    int iWeapFID = 0
    Weapon kW = akAlly.GetEquippedWeapon()
    if kW != None
        iWeapFID = kW.GetFormID()
    endif
    int iTargetFID = 0
    int iTargetRaceFID = 0
    string sTargetFaction = ""
    bool bTargetPA = false
    int iTargetWeapFID = 0
    if bCombat
        Actor kTarg = akAlly.GetCombatTarget()
        if kTarg != None
            ActorBase kTB = kTarg.GetActorBase()
            if kTB != None
                iTargetFID = kTB.GetFormID()
            endif
            Race kTR = kTarg.GetRace()
            if kTR != None
                iTargetRaceFID = kTR.GetFormID()
            endif
            sTargetFaction = DetectActorFactionTag(kTarg)
            bTargetPA = kTarg.IsInPowerArmor()
            Weapon kTW = kTarg.GetEquippedWeapon()
            if kTW != None
                iTargetWeapFID = kTW.GetFormID()
            endif
        endif
    endif
    string sNamePart = ""
    if sKnownName != ""
        sNamePart = "\"name\":\"" + sKnownName + "\","
    endif
    return "{" + sNamePart + "\"base_fid\":" + iBaseFID + ",\"race_fid\":" + iRaceFID + ",\"hp\":" + iHP + ",\"dist_m\":" + iDistM + ",\"in_combat\":" + BoolToJson(bCombat) + ",\"bleedout\":" + BoolToJson(bBleed) + ",\"weap_fid\":" + iWeapFID + ",\"weap_drawn\":" + BoolToJson(bWeapDrawn) + ",\"sneaking\":" + BoolToJson(bSneak) + ",\"sprinting\":" + BoolToJson(bSprint) + ",\"power_armor\":" + BoolToJson(bPA) + ",\"sitting\":" + BoolToJson(bSit) + ",\"sleeping\":" + BoolToJson(bSleep) + ",\"talking\":" + BoolToJson(bTalk) + ",\"doing_favor\":" + BoolToJson(bFavor) + ",\"teammate\":" + BoolToJson(bTeam) + ",\"target_fid\":" + iTargetFID + ",\"target_race_fid\":" + iTargetRaceFID + ",\"target_faction\":\"" + sTargetFaction + "\",\"target_pa\":" + BoolToJson(bTargetPA) + ",\"target_weap_fid\":" + iTargetWeapFID + "}"
EndFunction

string Function BuildNotableNpcJson(Actor akPlayer, Actor akNpc)
    if akNpc == None || akNpc.IsDead() || akNpc.IsDisabled()
        return ""
    endif
    if !IsCompanionInSpeechRange(akNpc, akPlayer, 2200.0)
        return ""
    endif
    int iBaseFID = 0
    ActorBase kBase = akNpc.GetActorBase()
    if kBase != None
        iBaseFID = kBase.GetFormID()
    endif
    if iBaseFID == 0
        return ""
    endif
    int iDistM = (akPlayer.GetDistance(akNpc) * 0.01428) as int
    bool bTalk = akNpc.IsTalking()
    bool bScene = akNpc.IsInScene()
    bool bSit = akNpc.GetSitState() >= 3
    return "{\"base_fid\":" + iBaseFID + ",\"dist_m\":" + iDistM + ",\"talking\":" + BoolToJson(bTalk) + ",\"in_scene\":" + BoolToJson(bScene) + ",\"sitting\":" + BoolToJson(bSit) + "}"
EndFunction

string Function ComputeCompassDir(float afDX, float afDY)
    float fAbsX = Math.Abs(afDX)
    float fAbsY = Math.Abs(afDY)
    if fAbsX < 1.0 && fAbsY < 1.0
        return ""
    endif
    if fAbsY >= fAbsX * 2.414
        if afDY >= 0.0
            return "N"
        endif
        return "S"
    elseif fAbsX >= fAbsY * 2.414
        if afDX >= 0.0
            return "E"
        endif
        return "W"
    else
        if afDY >= 0.0
            if afDX >= 0.0
                return "NE"
            endif
            return "NW"
        else
            if afDX >= 0.0
                return "SE"
            endif
            return "SW"
        endif
    endif
EndFunction

bool Function IsFastReactiveEvent(string asEventName)
    if asEventName == "combat_kill" || asEventName == "player_pickup" || asEventName == "combat_start" || asEventName == "combat_taunt" || asEventName == "combat_end"
        return true
    endif
    if asEventName == "companion_item_given" || asEventName == "player_gear_changed" || asEventName == "player_drop_item" || asEventName == "ally_healed" || asEventName == "ally_hurt"
        return true
    endif
    if asEventName == "companion_hurt" || asEventName == "companion_recovered" || asEventName == "player_hurt" || asEventName == "player_lockpicking" || asEventName == "player_hacking" || asEventName == "player_fall_damage" || asEventName == "player_crippled"
        return true
    endif
    if asEventName == "player_wait" || asEventName == "player_rads" || asEventName == "player_sleep" || asEventName == "player_swimming" || asEventName == "player_sit_furniture" || asEventName == "player_get_up" || asEventName == "player_sneak_start" || asEventName == "player_power_armor_change" || asEventName == "player_overencumbered" || asEventName == "player_trespassing" || asEventName == "player_radio_changed" || asEventName == "player_workbench_modding"
        return true
    endif
    return false
EndFunction

Function EmitSnapshot(string asEventName, bool abForceFast = false)
    Actor kPlayer = Game.GetPlayer()
    if kPlayer == None
        return
    endif
    Actor kPiper = GetPiperActor()
    float fFastChkRT = Utility.GetCurrentRealTime()
    if asEventName == "telemetry_sync" && fLastEvDetectRT <= 0.0
        fLastEvDetectRT = fFastChkRT
    endif
    bool bPlayerCombatFast = kPlayer.IsInCombat()
    bool bPiperCombatFast = (kPiper != None && kPiper.IsInCombat())
    bool bInCombatFast = bPlayerCombatFast || bPiperCombatFast || (fLastCombatKillRT > 0.0 && fFastChkRT >= fLastCombatKillRT && (fFastChkRT - fLastCombatKillRT) < 10.0)
    bool bTelemetryFast = (asEventName == "telemetry_sync") && bHasCachedWorldMeta && (bInCombatFast || IsSpeechWindowBusy(fFastChkRT) || (fLastFullTelemetryRT > 0.0 && fFastChkRT >= fLastFullTelemetryRT && (fFastChkRT - fLastFullTelemetryRT) < 24.0))
    bool bFastSnap = abForceFast || (bHasCachedWorldMeta && (IsFastReactiveEvent(asEventName) || bTelemetryFast))
    if !bFastSnap && (fLastPartyRefreshRT <= 0.0 || fFastChkRT < fLastPartyRefreshRT || (fFastChkRT - fLastPartyRefreshRT) >= 12.0)
        RefreshPartyCompanions(kPlayer, kPiper)
        CooperativeLipPoll(kPlayer, kPiper)
    endif

    float fGameTime = Utility.GetCurrentGameTime()
    int iDays = fGameTime as int
    float fHoursTotal = (fGameTime - iDays) * 24.0
    int iHour = fHoursTotal as int
    int iMin = ((fHoursTotal - iHour) * 60.0) as int
    string sHour = "" + iHour
    if iHour < 10
        sHour = "0" + iHour
    endif
    string sMin = "" + iMin
    if iMin < 10
        sMin = "0" + iMin
    endif
    string sGameHour = sHour + ":" + sMin
    sCachedGameHour = sGameHour
    iCachedDaysPassed = iDays

    int iLocFID = iLastTelemetryLocFID
    bool bLocCleared = bWasLocCleared
    int iCellFID = iLastTelemetryCellFID
    bool bInterior = bCachedInterior
    int iWSFID = iCachedWSFID
    if !bFastSnap || asEventName == "telemetry_sync" || (iLastTelemetryLocFID == 0 && iLastTelemetryCellFID == 0)
        iLocFID = 0
        Location kLoc = kPlayer.GetCurrentLocation()
        if kLoc != None
            iLocFID = kLoc.GetFormID()
            if !bFastSnap
                bLocCleared = kLoc.IsCleared()
            endif
        endif

        iCellFID = 0
        bInterior = false
        Cell kCell = kPlayer.GetParentCell()
        if kCell != None
            iCellFID = kCell.GetFormID()
            bInterior = kCell.IsInterior()
        endif

        iWSFID = 0
        WorldSpace kWS = kPlayer.GetWorldSpace()
        if kWS != None
            iWSFID = kWS.GetFormID()
        endif
        iLastTelemetryLocFID = iLocFID
        iLastTelemetryCellFID = iCellFID
        bCachedInterior = bInterior
        iCachedWSFID = iWSFID
        if !bFastSnap
            float fSyncEndRT = Utility.GetCurrentRealTime()
            fLastTelemetrySyncRT = fSyncEndRT
            if asEventName == "telemetry_sync"
                fLastFullTelemetryRT = fSyncEndRT
            endif
        endif
    endif

    int iWthrFID = iCachedWthrFID
    int iWthrClass = iCachedWthrClass
    int iOutWthrFID = iCachedOutWthrFID
    int iOutWthrClass = iCachedOutWthrClass
    int iWthrTrans = iCachedWthrTrans
    int iLightLevel = kPlayer.GetLightLevel() as int
    iCachedLightLevel = iLightLevel
    bool bRadioOn = bWasRadioOn
    int iRadioFreq = iLastRadioFreq
    if !bInterior
        Weather kWthr = Weather.GetCurrentWeather()
        iWthrFID = 0
        iWthrClass = 0
        if kWthr != None
            iWthrFID = kWthr.GetFormID()
            iWthrClass = kWthr.GetClassification()
        endif
        iCachedWthrFID = iWthrFID
        iCachedWthrClass = iWthrClass
    endif
    if !bFastSnap
        Weather kOutWthr = Weather.GetOutgoingWeather()
        iOutWthrFID = 0
        iOutWthrClass = 0
        if kOutWthr != None
            iOutWthrFID = kOutWthr.GetFormID()
            iOutWthrClass = kOutWthr.GetClassification()
        endif
        iWthrTrans = (Weather.GetCurrentWeatherTransition() * 100.0) as int
        bRadioOn = Game.IsPlayerRadioOn()
        iRadioFreq = 0
        if bRadioOn
            iRadioFreq = (Game.GetPlayerRadioFrequency() * 10.0) as int
        endif
        iCachedOutWthrFID = iOutWthrFID
        iCachedOutWthrClass = iOutWthrClass
        iCachedWthrTrans = iWthrTrans
    endif

    int iPlayerHP = iLastPlayerHP
    if iPlayerHP <= 0
        iPlayerHP = 100
    endif
    int iPlayerRads = iLastPlayerRads
    bool bPlayerCombat = bPlayerCombatFast
    bool bPlayerSneak = false
    bool bPlayerPA = bWasInPowerArmor
    bool bPlayerEncumb = bWasOverEncumbered
    bool bPlayerTresp = bWasTrespassing
    int iWeapFID = iCachedPlayerWeapFID
    if !bFastSnap
        iPlayerHP = (kPlayer.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
        iPlayerRads = GetPlayerRads(kPlayer)
        bPlayerSneak = kPlayer.IsSneaking()
        bPlayerPA = kPlayer.IsInPowerArmor()
        bPlayerEncumb = kPlayer.IsOverEncumbered()
        bPlayerTresp = kPlayer.IsTrespassing()
        iWeapFID = 0
        Weapon kWeap = kPlayer.GetEquippedWeapon()
        if kWeap != None
            iWeapFID = kWeap.GetFormID()
        endif
        iCachedPlayerWeapFID = iWeapFID
    endif

    int iPiperHP = 100
    bool bPiperCombat = bPiperCombatFast
    bool bPiperBleed = bWasBleedingOut
    int iPiperDistM = iCachedPiperDistM
    bool bRecruited = bCachedPiperActive
    if !bFastSnap || !bRecruited
        bRecruited = IsPiperActiveCompanion(kPlayer, kPiper)
        bCachedPiperActive = bRecruited
    endif
    int iAffinity = iCachedPiperAffinity
    if !bFastSnap
        iAffinity = GetPiperAffinity(kPiper)
        iCachedPiperAffinity = iAffinity
        bCachedPiperRomantic = GetPiperIsRomantic(kPiper)
        bCachedGiftOfGab = GetPlayerHasGiftOfGab(kPlayer)
        bCachedLoversEmbrace = GetPlayerHasLoversEmbrace(kPlayer)
    endif
    string sStance = "following"
    if !bRecruited
        sStance = "diamond_city"
    endif
    int iPiperWeapFID = iCachedPiperWeapFID
    bool bPiperWeapDrawn = bPiperCombatFast
    bool bPiperSneak = bPlayerSneak
    bool bPiperPA = false
    bool bPiperSit = false
    if kPiper != None
        iPiperDistM = (kPlayer.GetDistance(kPiper) * 0.01428) as int
        if iPiperDistM > 60
            iPiperDistM = 3
        endif
        iCachedPiperDistM = iPiperDistM
    endif
    if kPiper != None && !bFastSnap
        iPiperHP = (kPiper.GetValuePercentage(Game.GetHealthAV()) * 100.0) as int
        bPiperBleed = kPiper.IsBleedingOut()
        bPiperWeapDrawn = kPiper.IsWeaponDrawn()
        bPiperSneak = kPiper.IsSneaking()
        bPiperPA = kPiper.IsInPowerArmor()
        bPiperSit = kPiper.GetSitState() >= 3
        iPiperWeapFID = 0
        Weapon kPW = kPiper.GetEquippedWeapon()
        if kPW != None
            iPiperWeapFID = kPW.GetFormID()
        endif
        iCachedPiperWeapFID = iPiperWeapFID
    endif

    ; Refresh active quests immediately on interactive / narrative / location / quest snapshots
    if !bFastSnap && (sCachedQuestsJson == "" || asEventName == "open_chat" || asEventName == "what_do_you_think" || asEventName == "campfire" || asEventName == "quest_progress" || asEventName == "location_arrived" || asEventName == "location_cleared" || asEventName == "follow_me")
        RefreshActiveQuestsCache()
        CooperativeLipPoll(kPlayer, kPiper)
    endif

    string sParty = sCachedPartyJson
    string sNotables = sCachedNotablesJson
    string sNearby = sCachedNearbyJson
    string sStoryFlags = sCachedStoryFlags
    if sStoryFlags == ""
        sStoryFlags = "[]"
    endif
    int iMarkerFID = iCachedMarkerFID
    int iMarkerDistM = iCachedMarkerDistM
    string sMarkerDir = sCachedMarkerDir
    int iGameYear = iCachedGameYear
    int iGameMonth = iCachedGameMonth
    int iGameDay = iCachedGameDay
    int iDaysPassed = iCachedDaysPassed
    int iDifficulty = iCachedDifficulty
    int iPlayerLevel = iCachedPlayerLevel
    int iPlayerAP = iCachedPlayerAP
    int iPlayerCaps = iCachedPlayerCaps
    int iStimpaks = iCachedStimpaks
    int iRadAway = iCachedRadAway
    int iBobbyPins = iCachedBobbyPins
    int iTalkingToFID = 0
    int iLocsDisc = iCachedLocsDisc
    int iQuestsDone = iCachedQuestsDone
    int iWorkshops = iCachedWorkshops

    if bFastSnap
        if asEventName == "combat_kill" && iLastKilledEnemyFID != 0
            sNearby = "{\"base_fid\":" + iLastKilledEnemyFID + ",\"race_fid\":" + iLastKilledEnemyRaceFID + ",\"faction\":\"" + sLastKilledEnemyFaction + "\",\"power_armor\":" + BoolToJson(bLastKilledEnemyPA) + ",\"weap_fid\":" + iLastKilledEnemyWeapFID + ",\"dist_m\":8,\"dead\":true,\"in_combat\":false,\"hostile\":true,\"teammate\":false}"
            kLastKilledEnemy = None
        elseif asEventName == "combat_kill" || asEventName == "combat_taunt" || asEventName == "combat_start"
            Actor kFastAct1 = None
            if asEventName == "combat_kill" && kLastKilledEnemy != None
                kFastAct1 = kLastKilledEnemy
                kLastKilledEnemy = None
            endif
            if kFastAct1 == None && kPiper != None
                Actor kCandP = kPiper.GetCombatTarget()
                if kCandP != None && !kCandP.IsDead() && !kCandP.IsDisabled()
                    kFastAct1 = kCandP
                endif
            endif
            if kFastAct1 == None && kPartyComp1 != None && !kPartyComp1.IsDead()
                Actor kCandC1 = kPartyComp1.GetCombatTarget()
                if kCandC1 != None && !kCandC1.IsDead() && !kCandC1.IsDisabled()
                    kFastAct1 = kCandC1
                endif
            endif
            if kFastAct1 == None && kPartyComp2 != None && !kPartyComp2.IsDead()
                Actor kCandC2 = kPartyComp2.GetCombatTarget()
                if kCandC2 != None && !kCandC2.IsDead() && !kCandC2.IsDisabled()
                    kFastAct1 = kCandC2
                endif
            endif
            if kFastAct1 == None && kPartyComp3 != None && !kPartyComp3.IsDead()
                Actor kCandC3 = kPartyComp3.GetCombatTarget()
                if kCandC3 != None && !kCandC3.IsDead() && !kCandC3.IsDisabled()
                    kFastAct1 = kCandC3
                endif
            endif
            if kFastAct1 == None && kPartyComp4 != None && !kPartyComp4.IsDead()
                Actor kCandC4 = kPartyComp4.GetCombatTarget()
                if kCandC4 != None && !kCandC4.IsDead() && !kCandC4.IsDisabled()
                    kFastAct1 = kCandC4
                endif
            endif
            if kFastAct1 == None
                Actor kCandPl = kPlayer.GetCombatTarget()
                if kCandPl != None && !kCandPl.IsDead() && !kCandPl.IsDisabled()
                    kFastAct1 = kCandPl
                endif
            endif
            if kFastAct1 == None && kTrackedEnemy2 != None && !kTrackedEnemy2.IsDead() && !kTrackedEnemy2.IsDisabled()
                kFastAct1 = kTrackedEnemy2
            endif
            if kFastAct1 == None && kTrackedEnemy3 != None && !kTrackedEnemy3.IsDead() && !kTrackedEnemy3.IsDisabled()
                kFastAct1 = kTrackedEnemy3
            endif
            if kFastAct1 == None && kTrackedEnemy1 != None && !kTrackedEnemy1.IsDead() && !kTrackedEnemy1.IsDisabled()
                kFastAct1 = kTrackedEnemy1
            endif
            if kFastAct1 == None && (asEventName == "combat_taunt" || asEventName == "combat_start")
                kFastAct1 = FindClosestLiveHostile(kPlayer, kPiper)
            endif
            if kFastAct1 != None
                if asEventName != "combat_kill"
                    RecordCombatEnemyMeta(kFastAct1)
                endif
                sNearby = BuildActorJson(kPlayer, kPiper, kFastAct1)
            elseif (asEventName == "combat_taunt" || asEventName == "combat_start") && (iLastCombatEnemyFID != 0 || iLastCombatEnemyRaceFID != 0)
                sNearby = "{\"base_fid\":" + iLastCombatEnemyFID + ",\"race_fid\":" + iLastCombatEnemyRaceFID + ",\"faction\":\"" + sLastCombatEnemyFaction + "\",\"power_armor\":" + BoolToJson(bLastCombatEnemyPA) + ",\"weap_fid\":" + iLastCombatEnemyWeapFID + ",\"dist_m\":10,\"dead\":false,\"in_combat\":true,\"hostile\":true,\"teammate\":false}"
            else
                sNearby = ""
            endif
        endif
    else
        ; Build active party companions JSON list (4 slots)
        sParty = ""
        string sP1 = BuildPartyCompanionJson(kPlayer, kPartyComp1)
        if sP1 != ""
            sParty = sP1
        endif
        string sP2 = BuildPartyCompanionJson(kPlayer, kPartyComp2)
        if sP2 != ""
            if sParty != ""
                sParty = sParty + "," + sP2
            else
                sParty = sP2
            endif
        endif
        string sP3 = BuildPartyCompanionJson(kPlayer, kPartyComp3)
        if sP3 != ""
            if sParty != ""
                sParty = sParty + "," + sP3
            else
                sParty = sP3
            endif
        endif
        string sP4 = BuildPartyCompanionJson(kPlayer, kPartyComp4)
        if sP4 != ""
            if sParty != ""
                sParty = sParty + "," + sP4
            else
                sParty = sP4
            endif
        endif
        sCachedPartyJson = sParty

        ; Build nearby notable unique NPCs JSON list
        sNotables = ""
        string sN1 = BuildNotableNpcJson(kPlayer, kNotable1)
        if sN1 != ""
            sNotables = sN1
        endif
        string sN2 = BuildNotableNpcJson(kPlayer, kNotable2)
        if sN2 != ""
            if sNotables != ""
                sNotables = sNotables + "," + sN2
            else
                sNotables = sN2
            endif
        endif
        string sN3 = BuildNotableNpcJson(kPlayer, kNotable3)
        if sN3 != ""
            if sNotables != ""
                sNotables = sNotables + "," + sN3
            else
                sNotables = sN3
            endif
        endif
        string sN4 = BuildNotableNpcJson(kPlayer, kNotable4)
        if sN4 != ""
            if sNotables != ""
                sNotables = sNotables + "," + sN4
            else
                sNotables = sN4
            endif
        endif
        string sN5 = BuildNotableNpcJson(kPlayer, kNotable5)
        if sN5 != ""
            if sNotables != ""
                sNotables = sNotables + "," + sN5
            else
                sNotables = sN5
            endif
        endif
        sCachedNotablesJson = sNotables
        CooperativeLipPoll(kPlayer, kPiper)

        ; 360-degree directional actor & corpse scanner (avoids matching kPlayer at distance 0)
        float fPX = kPlayer.GetPositionX()
        float fPY = kPlayer.GetPositionY()
        float fPZ = kPlayer.GetPositionZ()

        Actor kAct1 = None
        if asEventName == "combat_kill" && kLastKilledEnemy != None
            kAct1 = kLastKilledEnemy
            kLastKilledEnemy = None
        endif
        if kAct1 == None
            kAct1 = kPlayer.GetCombatTarget()
        endif
        if kAct1 == None && kPiper != None
            kAct1 = kPiper.GetCombatTarget()
        endif
        if kAct1 == None && kPartyComp1 != None
            kAct1 = kPartyComp1.GetCombatTarget()
        endif

        Actor kAct2 = Game.FindClosestActor(fPX + 380.0, fPY, fPZ, 1200.0)
        if kAct2 == kPlayer || kAct2 == kPiper || kAct2 == kAct1 || IsPartyCompanionActor(kAct2)
            kAct2 = Game.FindClosestActor(fPX - 380.0, fPY, fPZ, 1200.0)
            if kAct2 == kPlayer || kAct2 == kPiper || kAct2 == kAct1 || IsPartyCompanionActor(kAct2)
                kAct2 = None
            endif
        endif

        Actor kAct3 = Game.FindClosestActor(fPX, fPY + 380.0, fPZ, 1200.0)
        if kAct3 == kPlayer || kAct3 == kPiper || kAct3 == kAct1 || kAct3 == kAct2 || IsPartyCompanionActor(kAct3)
            kAct3 = Game.FindClosestActor(fPX, fPY - 380.0, fPZ, 1200.0)
            if kAct3 == kPlayer || kAct3 == kPiper || kAct3 == kAct1 || kAct3 == kAct2 || IsPartyCompanionActor(kAct3)
                kAct3 = None
            endif
        endif

        Actor kAct4 = Game.FindRandomActorFromRef(kPlayer, 2000.0)
        if kAct4 == kPlayer || kAct4 == kPiper || kAct4 == kAct1 || kAct4 == kAct2 || kAct4 == kAct3 || IsPartyCompanionActor(kAct4)
            kAct4 = None
        endif

        sNearby = ""
        string sA1 = BuildActorJson(kPlayer, kPiper, kAct1)
        if sA1 != ""
            sNearby = sA1
        endif
        string sA2 = BuildActorJson(kPlayer, kPiper, kAct2)
        if sA2 != ""
            if sNearby != ""
                sNearby = sNearby + "," + sA2
            else
                sNearby = sA2
            endif
        endif
        string sA3 = BuildActorJson(kPlayer, kPiper, kAct3)
        if sA3 != ""
            if sNearby != ""
                sNearby = sNearby + "," + sA3
            else
                sNearby = sA3
            endif
        endif
        string sA4 = BuildActorJson(kPlayer, kPiper, kAct4)
        if sA4 != ""
            if sNearby != ""
                sNearby = sNearby + "," + sA4
            else
                sNearby = sA4
            endif
        endif
        sCachedNearbyJson = sNearby
        CooperativeLipPoll(kPlayer, kPiper)

        sStoryFlags = BuildStoryFlagsJson(kPlayer, kPiper)
        sCachedStoryFlags = sStoryFlags
        CooperativeLipPoll(kPlayer, kPiper)

        ; Exterior nearest MapMarker landmark sensor (pinpoints Back Street Apparel, Hangman's Alley, etc.)
        iMarkerFID = 0
        iMarkerDistM = -1
        sMarkerDir = ""
        if !bInterior
            if MapMarkerBaseCached == None
                MapMarkerBaseCached = Game.GetFormFromFile(0x00000010, "Fallout4.esm")
            endif
            if MapMarkerBaseCached != None
                ObjectReference kNearMarker = Game.FindClosestReferenceOfTypeFromRef(MapMarkerBaseCached, kPlayer, 20000.0)
                if kNearMarker == None
                    kNearMarker = Game.FindClosestReferenceOfTypeFromRef(MapMarkerBaseCached, kPlayer, 36000.0)
                endif
                if kNearMarker != None
                    iMarkerFID = kNearMarker.GetFormID()
                    iMarkerDistM = (kPlayer.GetDistance(kNearMarker) * 0.01428) as int
                    sMarkerDir = ComputeCompassDir(fPX - kNearMarker.GetPositionX(), fPY - kNearMarker.GetPositionY())
                endif
            endif
        endif
        iCachedMarkerFID = iMarkerFID
        iCachedMarkerDistM = iMarkerDistM
        sCachedMarkerDir = sMarkerDir

        ; Extended Engine Calendar, Difficulty & Player/Inventory World-State Senses
        if GameYearGlob == None
            GameYearGlob = Game.GetFormFromFile(0x00000035, "Fallout4.esm") as GlobalVariable
        endif
        if GameMonthGlob == None
            GameMonthGlob = Game.GetFormFromFile(0x00000036, "Fallout4.esm") as GlobalVariable
        endif
        if GameDayGlob == None
            GameDayGlob = Game.GetFormFromFile(0x00000037, "Fallout4.esm") as GlobalVariable
        endif
        if GameDaysPassedGlob == None
            GameDaysPassedGlob = Game.GetFormFromFile(0x00000039, "Fallout4.esm") as GlobalVariable
        endif
        if ActionPointsAV == None
            ActionPointsAV = Game.GetFormFromFile(0x000002D5, "Fallout4.esm") as ActorValue
        endif
        if StimpakBaseCached == None
            StimpakBaseCached = Game.GetFormFromFile(0x00023736, "Fallout4.esm")
        endif
        if RadAwayBaseCached == None
            RadAwayBaseCached = Game.GetFormFromFile(0x00023742, "Fallout4.esm")
        endif
        if BobbyPinBaseCached == None
            BobbyPinBaseCached = Game.GetFormFromFile(0x0000000A, "Fallout4.esm")
        endif

        iGameYear = 2287
        iGameMonth = 10
        iGameDay = 23
        iDaysPassed = iDays
        if GameYearGlob != None
            iGameYear = GameYearGlob.GetValueInt()
        endif
        if GameMonthGlob != None
            iGameMonth = GameMonthGlob.GetValueInt()
        endif
        if GameDayGlob != None
            iGameDay = GameDayGlob.GetValueInt()
        endif
        if GameDaysPassedGlob != None
            iDaysPassed = GameDaysPassedGlob.GetValueInt()
        endif
        iDifficulty = Game.GetDifficulty()
        iCachedGameYear = iGameYear
        iCachedGameMonth = iGameMonth
        iCachedGameDay = iGameDay
        iCachedDaysPassed = iDaysPassed
        iCachedDifficulty = iDifficulty

        iPlayerLevel = kPlayer.GetLevel()
        iPlayerAP = 100
        if ActionPointsAV != None
            iPlayerAP = (kPlayer.GetValuePercentage(ActionPointsAV) * 100.0) as int
        endif
        iPlayerCaps = kPlayer.GetGoldAmount()
        iStimpaks = 0
        if StimpakBaseCached != None
            iStimpaks = kPlayer.GetItemCount(StimpakBaseCached)
        endif
        iRadAway = 0
        if RadAwayBaseCached != None
            iRadAway = kPlayer.GetItemCount(RadAwayBaseCached)
        endif
        iBobbyPins = 0
        if BobbyPinBaseCached != None
            iBobbyPins = kPlayer.GetItemCount(BobbyPinBaseCached)
        endif
        Actor kDialTarg = kPlayer.GetDialogueTarget()
        if kDialTarg != None && kDialTarg != kPlayer && kDialTarg != kPiper
            ActorBase kDTB = kDialTarg.GetActorBase()
            if kDTB != None
                iTalkingToFID = kDTB.GetFormID()
            endif
        endif
        iLocsDisc = Game.QueryStat("Locations Discovered")
        iQuestsDone = Game.QueryStat("Quests Completed")
        iWorkshops = Game.QueryStat("Workshops Unlocked")
        iCachedPlayerLevel = iPlayerLevel
        iCachedPlayerAP = iPlayerAP
        iCachedPlayerCaps = iPlayerCaps
        iCachedStimpaks = iStimpaks
        iCachedRadAway = iRadAway
        iCachedBobbyPins = iBobbyPins
        iCachedLocsDisc = iLocsDisc
        iCachedQuestsDone = iQuestsDone
        iCachedWorkshops = iWorkshops
        bHasCachedWorldMeta = true
    endif

    bool bPWeapDrawn = bPlayerCombatFast
    bool bPIronSights = false
    bool bPSprinting = false
    bool bPSitting = false
    if !bFastSnap
        bPWeapDrawn = kPlayer.IsWeaponDrawn()
        bPIronSights = kPlayer.IsInIronSights()
        bPSprinting = kPlayer.IsSprinting()
        bPSitting = kPlayer.GetSitState() >= 3
    endif

    int iBatchOut = iPlayerPickupBatchTotal
    if iBatchOut < 1
        iBatchOut = 1
    endif
    string sPlayerJson = "{\"hp\":" + iPlayerHP + ",\"ap\":" + iPlayerAP + ",\"level\":" + iPlayerLevel + ",\"rads\":" + iPlayerRads + ",\"caps\":" + iPlayerCaps + ",\"stimpaks\":" + iStimpaks + ",\"radaway\":" + iRadAway + ",\"bobby_pins\":" + iBobbyPins + ",\"in_combat\":" + BoolToJson(bPlayerCombat) + ",\"weap_drawn\":" + BoolToJson(bPWeapDrawn) + ",\"iron_sights\":" + BoolToJson(bPIronSights) + ",\"sneaking\":" + BoolToJson(bPlayerSneak) + ",\"sprinting\":" + BoolToJson(bPSprinting) + ",\"sitting\":" + BoolToJson(bPSitting) + ",\"in_power_armor\":" + BoolToJson(bPlayerPA) + ",\"overencumbered\":" + BoolToJson(bPlayerEncumb) + ",\"trespassing\":" + BoolToJson(bPlayerTresp) + ",\"talking_to_fid\":" + iTalkingToFID + ",\"locs_disc\":" + iLocsDisc + ",\"quests_done\":" + iQuestsDone + ",\"workshops\":" + iWorkshops + ",\"weapon_fid\":" + iWeapFID + ",\"gear_fid\":" + iLastPlayerGearFID + ",\"gear_kind\":\"" + sLastPlayerGearKind + "\",\"pickup_fid\":" + iLastPlayerPickupFID + ",\"pickup_kind\":\"" + sLastPlayerPickupKind + "\",\"pickup_count\":" + iLastPlayerPickupCount + ",\"pickup_val\":" + iLastPlayerPickupVal + ",\"pickup_batch_total\":" + iBatchOut + ",\"dropped_fid\":" + iLastDroppedItemFID + ",\"furn_fid\":" + iLastFurnitureFID + ",\"sleep_hours\":" + iLastSleepWaitHours + "}"
    string sCompJson = "{\"hp\":" + iPiperHP + ",\"in_combat\":" + BoolToJson(bPiperCombat) + ",\"bleedout\":" + BoolToJson(bPiperBleed) + ",\"weap_drawn\":" + BoolToJson(bPiperWeapDrawn) + ",\"sneaking\":" + BoolToJson(bPiperSneak) + ",\"in_power_armor\":" + BoolToJson(bPiperPA) + ",\"sitting\":" + BoolToJson(bPiperSit) + ",\"distance_m\":" + iPiperDistM + ",\"recruited\":" + BoolToJson(bRecruited) + ",\"affinity\":" + iAffinity + ",\"romantic\":" + BoolToJson(bCachedPiperRomantic) + ",\"gift_of_gab\":" + BoolToJson(bCachedGiftOfGab) + ",\"lovers_embrace\":" + BoolToJson(bCachedLoversEmbrace) + ",\"weapon_fid\":" + iPiperWeapFID + ",\"given_fid\":" + iLastGivenItemFID + ",\"given_kind\":\"" + sLastGivenItemKind + "\",\"stance\":\"" + sStance + "\"}"
    string sCombatMeta = "\"killer_role\":\"" + sLastKillerRole + "\",\"killer_fid\":" + iLastKillerFID + ",\"killed_fid\":" + iLastKilledEnemyFID + ",\"killed_race_fid\":" + iLastKilledEnemyRaceFID + ",\"killed_faction\":\"" + sLastKilledEnemyFaction + "\",\"killed_pa\":" + BoolToJson(bLastKilledEnemyPA) + ",\"killed_weap_fid\":" + iLastKilledEnemyWeapFID + ",\"ally_fid\":" + iLastAllyEventFID + ",\"ally_race_fid\":" + iLastAllyEventRaceFID + ",\"healer_role\":\"" + sLastHealerRole + "\",\"healer_fid\":" + iLastHealerFID + ",\"heal_target_role\":\"" + sLastHealTargetRole + "\""

    if asEventName == "companion_item_given"
        iLastGivenItemFID = 0
        sLastGivenItemKind = ""
    elseif asEventName == "player_pickup"
        iLastPlayerPickupFID = 0
        sLastPlayerPickupKind = ""
        iLastPlayerPickupCount = 1
        iLastPlayerPickupVal = 0
        iPlayerPickupBatchTotal = 0
        iBestPickupScore = -1
    elseif asEventName == "player_gear_changed"
        iLastPlayerGearFID = 0
        sLastPlayerGearKind = ""
    elseif asEventName == "player_drop_item"
        iLastDroppedItemFID = 0
    endif

    float fEmitRT = Utility.GetCurrentRealTime()
    fLastSnapshotEmitRT = fEmitRT
    if asEventName != "telemetry_sync"
        fLastReactiveEmitRT = fEmitRT
    endif
    int iPapyrusMs = 0
    if fLastEvDetectRT > 0.0 && fEmitRT >= fLastEvDetectRT && (fEmitRT - fLastEvDetectRT) < 60.0
        iPapyrusMs = ((fEmitRT - fLastEvDetectRT) * 1000.0) as int
    endif
    string sEvSrcOut = sLastEvSrc
    if sEvSrcOut == ""
        sEvSrcOut = asEventName
    endif
    bool bPiperTalkNow = (kPiper != None && kPiper.IsTalking())
    bool bVanillaBusyNow = bLastVanillaBusy
    if !bFastSnap
        bVanillaBusyNow = IsVanillaDialogueActive(kPlayer, kPiper)
    endif
    float fEvRtOut = fLastEvDetectRT
    if fEvRtOut <= 0.0
        fEvRtOut = fEmitRT
    endif
    sLastEvSrc = ""
    fLastEvDetectRT = -999.0

    string sEnvShiftOut = sEnvShiftKind
    if asEventName == "environment_shift"
        sEnvShiftKind = ""
    endif

    string sJson = "{\"event\":\"" + asEventName + "\",\"voiced_ingame\":false,\"ack_v\":2,\"vdrv\":" + BoolToJson(bDedicatedVoiceDriverOn) + ",\"ev_src\":\"" + sEvSrcOut + "\",\"env_shift_kind\":\"" + sEnvShiftOut + "\",\"ev_rt\":" + fEvRtOut + ",\"emit_rt\":" + fEmitRT + ",\"papyrus_ms\":" + iPapyrusMs + ",\"loop_ms\":" + iLastLoopMs + ",\"piper_talking\":" + BoolToJson(bPiperTalkNow) + ",\"vanilla_busy\":" + BoolToJson(bVanillaBusyNow) + ",\"in_menu\":" + BoolToJson(Utility.IsInMenuMode()) + ",\"game_hour\":\"" + sGameHour + "\",\"game_year\":" + iGameYear + ",\"game_month\":" + iGameMonth + ",\"game_day\":" + iGameDay + ",\"days_passed\":" + iDaysPassed + ",\"difficulty\":" + iDifficulty + ",\"loc_fid\":" + iLocFID + ",\"loc_cleared\":" + BoolToJson(bLocCleared) + ",\"cell_fid\":" + iCellFID + ",\"ws_fid\":" + iWSFID + ",\"marker_fid\":" + iMarkerFID + ",\"marker_dist\":" + iMarkerDistM + ",\"marker_dir\":\"" + sMarkerDir + "\",\"interior\":" + BoolToJson(bInterior) + ",\"light_level\":" + iLightLevel + ",\"radio_on\":" + BoolToJson(bRadioOn) + ",\"radio_freq\":" + iRadioFreq + ",\"weather_fid\":" + iWthrFID + ",\"weather_class\":" + iWthrClass + ",\"out_weather_fid\":" + iOutWthrFID + ",\"out_weather_class\":" + iOutWthrClass + ",\"weather_trans\":" + iWthrTrans + "," + sCombatMeta + ",\"story_flags\":" + sStoryFlags + ",\"player\":" + sPlayerJson + ",\"companion\":" + sCompJson + ",\"quests_raw\":[" + sCachedQuestsJson + "],\"party_raw\":[" + sParty + "],\"notables_raw\":[" + sNotables + "],\"nearby_raw\":[" + sNearby + "]}"

    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_SNAPSHOT] " + sJson)
    if asEventName != "telemetry_sync"
        ScheduleLipSyncPulses()
    endif
    if asEventName == "open_chat" || asEventName == "what_do_you_think" || asEventName == "campfire"
        iLipPulseCount = 2
        bAltLipSlot = false
        fLastLipEndRT = Utility.GetCurrentRealTime()
        UpdateGentleSpeechLookAt(kPiper, kPlayer)
    endif
EndFunction
