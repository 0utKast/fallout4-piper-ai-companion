Scriptname PiperVoiceDriverScript extends Quest

Actor PiperCachedRef = None
Topic LipDynamicCached = None
Topic LipShortCached = None
Topic LipLongCached = None
Topic LipAltCached = None
Topic LipStopCached = None

Topic DirectWarmCached = None
Topic DirectApproachCached = None
Topic DirectExprOnlyCached = None

Quest SceneQuestCached = None
Scene DirectReplySceneCached = None
Scene ApproachSceneCached = None
bool bSceneEventsRegistered = false
bool bSceneSessionActive = false
bool bApproachActive = false
float fApproachStartRT = -999.0
int iExprPollCounter = 0

ActorValue IsRomanticAV = None
ActorValue AffinityAV = None

Keyword FaceHappyKw = None
Keyword FaceFlirtingKw = None
Keyword FaceSarcasticKw = None
Keyword FaceAngryKw = None
Keyword FaceConcernedKw = None
Keyword FacePiperKw = None

Keyword BodyFriendlyKw = None
Keyword BodyConfidentKw = None
Keyword BodyIrritatedKw = None
Keyword BodyNervousKw = None

Idle IdleYes = None
Idle IdleShrug = None
Idle IdlePointing = None
Idle IdleNo = None
Idle IdleThinking = None

int iTimerVoice = 1
int iLipSlotIndex = 0
int iPollStep = 0
int iPreferredDirectSlot = 5
int iLastAckSlot = 0
int iLastCue = 0
int iGestureParity = 0
bool bCinematicSessionActive = false
bool bCinematicCamActive = false
float fCinematicStartRT = -999.0

bool bWasAISpeaking = false
bool bOurSayStarted = false
bool bSayAckLogged = false
int iOurSaySeq = 0
float fLastOurSayCallRT = -999.0
float fLastLipEndRT = -999.0
bool bLookAtActive = false
float fLastLookAtStartRT = -999.0
bool bRestraintSanitized = false
bool bWasInMenu = false
float fLastSafeCheckRT = -999.0
bool bSafeCached = false
string sCachedBlockReason = ""
string sLastBlockState = ""
float fLastBlockEmitRT = -999.0
bool bPendingLoadUnstick = false
float fVanillaTalkStartRT = -999.0
float fLastUnstickRT = -999.0

Actor Function GetPiperActor()
    if PiperCachedRef == None
        PiperCachedRef = Game.GetFormFromFile(0x00002F1F, "Fallout4.esm") as Actor
    endif
    return PiperCachedRef
EndFunction

Function EnsureSceneForms()
    if SceneQuestCached == None
        SceneQuestCached = Game.GetFormFromFile(0x000802, "PiperCompanionAI.esp") as Quest
    endif
    if DirectReplySceneCached == None
        DirectReplySceneCached = Game.GetFormFromFile(0x000920, "PiperCompanionAI.esp") as Scene
    endif
    if ApproachSceneCached == None
        ApproachSceneCached = Game.GetFormFromFile(0x000921, "PiperCompanionAI.esp") as Scene
    endif
    if DirectReplySceneCached != None && !bSceneEventsRegistered
        bSceneEventsRegistered = true
        RegisterForRemoteEvent(DirectReplySceneCached, "OnBegin")
        RegisterForRemoteEvent(DirectReplySceneCached, "OnEnd")
    endif
EndFunction

Function EnsureCinematicForms()
    if IsRomanticAV == None
        IsRomanticAV = Game.GetFormFromFile(0x00148DF6, "Fallout4.esm") as ActorValue
    endif
    if AffinityAV == None
        AffinityAV = Game.GetFormFromFile(0x000A1B80, "Fallout4.esm") as ActorValue
    endif
    if FaceHappyKw == None
        FaceHappyKw = Game.GetFormFromFile(0x000FA847, "Fallout4.esm") as Keyword
    endif
    if FaceFlirtingKw == None
        FaceFlirtingKw = Game.GetFormFromFile(0x00112004, "Fallout4.esm") as Keyword
    endif
    if FaceSarcasticKw == None
        FaceSarcasticKw = Game.GetFormFromFile(0x000FA84E, "Fallout4.esm") as Keyword
    endif
    if FaceAngryKw == None
        FaceAngryKw = Game.GetFormFromFile(0x000FA84A, "Fallout4.esm") as Keyword
    endif
    if FaceConcernedKw == None
        FaceConcernedKw = Game.GetFormFromFile(0x000FA84C, "Fallout4.esm") as Keyword
    endif
    if FacePiperKw == None
        FacePiperKw = Game.GetFormFromFile(0x00198BC6, "Fallout4.esm") as Keyword
    endif
    if BodyFriendlyKw == None
        BodyFriendlyKw = Game.GetFormFromFile(0x0003D290, "Fallout4.esm") as Keyword
    endif
    if BodyConfidentKw == None
        BodyConfidentKw = Game.GetFormFromFile(0x00022E49, "Fallout4.esm") as Keyword
    endif
    if BodyIrritatedKw == None
        BodyIrritatedKw = Game.GetFormFromFile(0x00024593, "Fallout4.esm") as Keyword
    endif
    if BodyNervousKw == None
        BodyNervousKw = Game.GetFormFromFile(0x0003D28F, "Fallout4.esm") as Keyword
    endif
    if IdleYes == None
        IdleYes = Game.GetFormFromFile(0x00038C7B, "Fallout4.esm") as Idle
    endif
    if IdleShrug == None
        IdleShrug = Game.GetFormFromFile(0x00038C7C, "Fallout4.esm") as Idle
    endif
    if IdlePointing == None
        IdlePointing = Game.GetFormFromFile(0x0013A445, "Fallout4.esm") as Idle
    endif
    if IdleNo == None
        IdleNo = Game.GetFormFromFile(0x00038C7A, "Fallout4.esm") as Idle
    endif
    if IdleThinking == None
        IdleThinking = Game.GetFormFromFile(0x001E81AC, "Fallout4.esm") as Idle
    endif
EndFunction

Function EmitVoiceState(string asState, float afNow)
    if asState == ""
        return
    endif
    if asState != sLastBlockState || fLastBlockEmitRT <= 0.0 || afNow < fLastBlockEmitRT || (afNow - fLastBlockEmitRT) >= 1.5
        sLastBlockState = asState
        fLastBlockEmitRT = afNow
        Debug.OpenUserLog("PiperCompanionBridge")
        Debug.TraceUser("PiperCompanionBridge", "[PIPER_VOICE_STATE] state=" + asState + " rt=" + afNow)
    endif
EndFunction

bool Function IsInSpeechRange(Actor akComp, Actor akPlayer, float afMaxDist)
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

string Function ComputeSafetyBlockReason(Actor akComp, Actor akPlayer)
    if akComp == None || akPlayer == None
        return "null_actor"
    endif
    if akComp.IsDead()
        return "dead"
    endif
    if akComp.IsBleedingOut()
        return "bleedout"
    endif
    if akComp.IsInDialogueWithPlayer()
        return "piper_dialogue"
    endif
    Actor kDT = akPlayer.GetDialogueTarget()
    if kDT != None && kDT.IsInDialogueWithPlayer()
        return "player_dialogue"
    endif
    bool bCombatNow = akPlayer.IsInCombat() || akComp.IsInCombat()
    if !bCombatNow && akPlayer.IsInScene() && akPlayer.IsTalking()
        return "player_scene"
    endif
    if !IsInSpeechRange(akComp, akPlayer, 3200.0)
        return "out_of_range"
    endif
    return ""
EndFunction

Function ClearLookAtIfActive(Actor akComp)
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
EndFunction

Function ApplyExpressiveArchetypes(Actor akComp, int aiCue, bool abPlayIdle = true)
    if akComp == None
        return
    endif
    EnsureCinematicForms()
    bool bRomantic = (IsRomanticAV != None && akComp.GetValue(IsRomanticAV) >= 1.0)
    Keyword kFace = FacePiperKw
    Keyword kBody = BodyFriendlyKw
    Idle kIdle = IdleYes

    if aiCue == 1 || aiCue == 5
        if bRomantic && FaceFlirtingKw != None
            kFace = FaceFlirtingKw
            kBody = BodyFriendlyKw
            if (iGestureParity % 2) == 0
                kIdle = IdleYes
            else
                kIdle = IdleShrug
            endif
            iGestureParity += 1
        elseif AffinityAV != None && akComp.GetValue(AffinityAV) < -100.0
            kFace = FaceAngryKw
            kBody = BodyIrritatedKw
            kIdle = IdleNo
        elseif akComp.GetValuePercentage(Game.GetHealthAV()) < 0.50
            kFace = FaceConcernedKw
            kBody = BodyNervousKw
            kIdle = IdleThinking
        else
            int iMod = iGestureParity % 3
            if iMod == 0
                kFace = FaceHappyKw
                kBody = BodyFriendlyKw
                kIdle = IdleYes
            elseif iMod == 1
                kFace = FaceSarcasticKw
                kBody = BodyConfidentKw
                kIdle = IdleShrug
            else
                kFace = FacePiperKw
                kBody = BodyConfidentKw
                kIdle = IdlePointing
            endif
            iGestureParity += 1
        endif
    endif

    if kFace != None
        akComp.ChangeAnimFaceArchetype(kFace)
    endif
    if kBody != None
        akComp.ChangeAnimArchetype(kBody)
    endif
    if abPlayIdle && !akComp.IsInCombat() && !akComp.IsSprinting() && akComp.GetSitState() == 0 && kIdle != None && !akComp.IsWeaponDrawn()
        akComp.PlayIdle(kIdle)
    endif
EndFunction

Function StartExpressionsOnlyDialogue(Actor akComp, Actor akPlayer, float afNow)
    if akComp == None || akPlayer == None
        return
    endif
    ApplyExpressiveArchetypes(akComp, 5)
    akComp.SetHeadTracking(true)
    akComp.SetLookAt(akPlayer, true)
    bLookAtActive = true
    fLastLookAtStartRT = afNow
    bCinematicSessionActive = true
    bSceneSessionActive = false
    fCinematicStartRT = afNow
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=expr_only rt=" + afNow)
EndFunction

Function StopApproachScene(string asReason, float afNow)
    if ApproachSceneCached != None && ApproachSceneCached.IsPlaying()
        ApproachSceneCached.Stop()
    endif
    if bApproachActive
        bApproachActive = false
        fApproachStartRT = -999.0
        Debug.OpenUserLog("PiperCompanionBridge")
        Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=approach_stop reason=" + asReason + " rt=" + afNow)
    endif
EndFunction

Function StartApproachToPlayer(Actor akComp, Actor akPlayer, float afNow)
    if akComp == None || akPlayer == None
        return
    endif
    EnsureSceneForms()
    if SceneQuestCached == None || ApproachSceneCached == None || bSceneSessionActive
        return
    endif
    float fDist = akPlayer.GetDistance(akComp)
    if akComp.IsInCombat() || akPlayer.IsInCombat() || akComp.GetCombatState() != 0 || Utility.IsInMenuMode() || akPlayer.IsSprinting() || akComp.IsInDialogueWithPlayer() || akComp.GetSitState() != 0
        Debug.OpenUserLog("PiperCompanionBridge")
        Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=approach_skip reason=busy dist=" + fDist + " rt=" + afNow)
        return
    endif
    if fDist <= 220.0
        Debug.OpenUserLog("PiperCompanionBridge")
        Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=approach_skip dist=" + fDist + " rt=" + afNow)
        return
    endif
    if fDist > 2400.0
        Debug.OpenUserLog("PiperCompanionBridge")
        Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=approach_skip reason=too_far dist=" + fDist + " rt=" + afNow)
        return
    endif
    if !SceneQuestCached.IsRunning()
        SceneQuestCached.Start()
    endif
    ReferenceAlias kAlias = SceneQuestCached.GetAlias(0) as ReferenceAlias
    if kAlias != None && kAlias.GetActorReference() != akComp
        kAlias.ForceRefTo(akComp)
    endif
    bApproachActive = true
    fApproachStartRT = afNow
    bOurSayStarted = false
    bSayAckLogged = false
    bWasAISpeaking = false
    ApproachSceneCached.ForceStart()
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=approach_start dist=" + fDist + " rt=" + afNow)
EndFunction

bool Function PositionPiperBesidePlayer(Actor akComp, Actor akPlayer, float afNow)
    if akComp == None || akPlayer == None
        return false
    endif
    if akComp.IsDead() || akComp.IsBleedingOut() || akComp.IsInCombat() || akPlayer.IsInCombat() || akComp.GetCombatState() != 0 || Utility.IsInMenuMode() || akComp.IsInDialogueWithPlayer()
        return false
    endif
    Cell kPCell = akPlayer.GetParentCell()
    Cell kCCell = akComp.GetParentCell()
    bool bSameLoc = false
    if kPCell != None && kCCell != None
        if kPCell == kCCell
            bSameLoc = true
        elseif !kPCell.IsInterior() && !kCCell.IsInterior() && akComp.GetWorldSpace() == akPlayer.GetWorldSpace()
            bSameLoc = true
        endif
    endif
    float fDist = akPlayer.GetDistance(akComp)
    if bSameLoc && fDist <= 270.0
        return false
    endif
    float fAng = akPlayer.GetAngleZ()
    int iSlot = 1
    akComp.MoveTo(akPlayer, Math.Sin(fAng + 28.0) * 185.0, Math.Cos(fAng + 28.0) * 185.0, 0.0, true)
    if !(akPlayer.HasDetectionLOS(akComp) || akPlayer.HasDirectLOS(akComp))
        iSlot = 2
        akComp.MoveTo(akPlayer, Math.Sin(fAng - 28.0) * 185.0, Math.Cos(fAng - 28.0) * 185.0, 0.0, true)
    endif
    if !(akPlayer.HasDetectionLOS(akComp) || akPlayer.HasDirectLOS(akComp))
        iSlot = 3
        akComp.MoveTo(akPlayer, Math.Sin(fAng) * 165.0, Math.Cos(fAng) * 165.0, 0.0, true)
    endif
    if !(akPlayer.HasDetectionLOS(akComp) || akPlayer.HasDirectLOS(akComp))
        iSlot = 4
        akComp.MoveTo(akPlayer, Math.Sin(fAng + 80.0) * 145.0, Math.Cos(fAng + 80.0) * 145.0, 0.0, true)
    endif
    if !(akPlayer.HasDetectionLOS(akComp) || akPlayer.HasDirectLOS(akComp))
        iSlot = 5
        akComp.MoveTo(akPlayer, Math.Sin(fAng - 80.0) * 145.0, Math.Cos(fAng - 80.0) * 145.0, 0.0, true)
    endif
    if !(akPlayer.HasDetectionLOS(akComp) || akPlayer.HasDirectLOS(akComp))
        iSlot = 6
        akComp.MoveTo(akPlayer, 0.0, 0.0, 0.0, true)
    endif
    Utility.Wait(0.10)
    bool bHasLos = akPlayer.HasDetectionLOS(akComp) || akPlayer.HasDirectLOS(akComp)
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=teleport_beside slot=" + iSlot + " prevDist=" + fDist + " newDist=" + akPlayer.GetDistance(akComp) + " los=" + bHasLos + " rt=" + afNow)
    return true
EndFunction

Function StartNativeCinematicScene(Actor akComp, Actor akPlayer, float afNow, bool abAllowTeleport = true)
    if akComp == None || akPlayer == None
        return
    endif
    EnsureSceneForms()
    if SceneQuestCached == None || DirectReplySceneCached == None
        StopApproachScene("fallback", afNow)
        StartExpressionsOnlyDialogue(akComp, akPlayer, afNow)
        return
    endif
    StopApproachScene("handoff", afNow)
    bool bTeleported = false
    if abAllowTeleport
        bTeleported = PositionPiperBesidePlayer(akComp, akPlayer, afNow)
    endif
    float fNowScene = Utility.GetCurrentRealTime()
    if !SceneQuestCached.IsRunning()
        SceneQuestCached.Start()
    endif
    ReferenceAlias kAlias = SceneQuestCached.GetAlias(0) as ReferenceAlias
    if kAlias != None && kAlias.GetActorReference() != akComp
        kAlias.ForceRefTo(akComp)
    endif
    bool bQuestRun = SceneQuestCached.IsRunning()
    bool bAliasOk = (kAlias != None && kAlias.GetActorReference() == akComp)
    ApplyExpressiveArchetypes(akComp, 1, false)
    akComp.SetHeadTracking(true)
    akComp.SetLookAt(akPlayer, true)
    bLookAtActive = true
    fLastLookAtStartRT = fNowScene

    if DirectReplySceneCached.IsPlaying()
        DirectReplySceneCached.Stop()
    endif
    bSceneSessionActive = true
    bCinematicSessionActive = true
    fCinematicStartRT = fNowScene
    bOurSayStarted = false
    bSayAckLogged = false
    bWasAISpeaking = true
    DirectReplySceneCached.ForceStart()

    bool bPlayingNow = DirectReplySceneCached.IsPlaying()
    int iWait = 0
    while !bPlayingNow && iWait < 12
        if akComp.IsInCombat() || akPlayer.IsInCombat() || Utility.IsInMenuMode()
            iWait = 12
        else
            Utility.Wait(0.08)
            iWait += 1
            bPlayingNow = DirectReplySceneCached.IsPlaying()
        endif
    endwhile
    if bPlayingNow && !bCinematicCamActive && !akComp.IsInCombat() && !akPlayer.IsInCombat() && akComp.GetCombatState() == 0
        if !Utility.IsInMenuMode() && !akPlayer.IsInScene() && !akComp.IsInDialogueWithPlayer() && !akPlayer.IsSprinting() && IsInSpeechRange(akComp, akPlayer, 1400.0)
            Game.StartDialogueCameraOrCenterOnTarget(akComp)
            bCinematicCamActive = true
        endif
    endif
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=scene_start questRun=" + bQuestRun + " aliasOk=" + bAliasOk + " playing=" + bPlayingNow + " cam=" + bCinematicCamActive + " tp=" + bTeleported + " dist=" + akPlayer.GetDistance(akComp) + " rt=" + fNowScene)
EndFunction

Function StopCinematicDialogue(Actor akComp, string asReason, float afNow)
    StopApproachScene(asReason, afNow)
    if DirectReplySceneCached != None && DirectReplySceneCached.IsPlaying()
        DirectReplySceneCached.Stop()
    endif
    if bCinematicCamActive
        Game.StopDialogueCamera(false, false)
        bCinematicCamActive = false
    endif
    if bCinematicSessionActive || bSceneSessionActive
        if akComp != None
            akComp.ChangeAnimFaceArchetype(None)
            akComp.ChangeAnimArchetype(None)
        endif
        bSceneSessionActive = false
        bCinematicSessionActive = false
        fCinematicStartRT = -999.0
        Debug.OpenUserLog("PiperCompanionBridge")
        Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=stop reason=" + asReason + " rt=" + afNow)
    endif
EndFunction

Event Scene.OnBegin(Scene akSender)
    if akSender == DirectReplySceneCached && !bCinematicCamActive
        Actor kComp = GetPiperActor()
        Actor kPlayer = Game.GetPlayer()
        if kComp != None && kPlayer != None && !kComp.IsInCombat() && !kPlayer.IsInCombat() && kComp.GetCombatState() == 0
            if !Utility.IsInMenuMode() && !kPlayer.IsInScene() && !kComp.IsInDialogueWithPlayer() && !kPlayer.IsSprinting() && IsInSpeechRange(kComp, kPlayer, 1400.0)
                Game.StartDialogueCameraOrCenterOnTarget(kComp)
                bCinematicCamActive = true
            endif
        endif
    endif
EndEvent

Event Scene.OnEnd(Scene akSender)
    if akSender == DirectReplySceneCached
        float fNow = Utility.GetCurrentRealTime()
        bOurSayStarted = false
        bSayAckLogged = false
        bWasAISpeaking = false
        fLastLipEndRT = fNow
        StopCinematicDialogue(GetPiperActor(), "scene_end", fNow)
    endif
EndEvent

Function UpdateGentleLookAt(Actor akComp, Actor akPlayer)
    if akComp == None || akPlayer == None
        return
    endif
    if akComp.IsDead() || akComp.IsBleedingOut() || akComp.IsInDialogueWithPlayer() || akComp.IsInCombat() || akPlayer.IsInCombat() || akComp.GetCombatState() != 0
        ClearLookAtIfActive(akComp)
        return
    endif
    if !IsInSpeechRange(akComp, akPlayer, 650.0) || akPlayer.IsSprinting()
        ClearLookAtIfActive(akComp)
        return
    endif
    if !bRestraintSanitized
        akComp.SetRestrained(false)
        bRestraintSanitized = true
    endif
    float fPlayerHeadingToComp = Math.Abs(akPlayer.GetHeadingAngle(akComp))
    float fAbsCompHeading = Math.Abs(akComp.GetHeadingAngle(akPlayer))
    float fNow = Utility.GetCurrentRealTime()
    if fAbsCompHeading <= 105.0 || fPlayerHeadingToComp <= 80.0
        if !bLookAtActive || fLastLookAtStartRT <= 0.0 || fNow < fLastLookAtStartRT || (fNow - fLastLookAtStartRT) >= 4.0
            akComp.SetHeadTracking(true)
            akComp.SetLookAt(akPlayer, bCinematicSessionActive)
            bLookAtActive = true
            fLastLookAtStartRT = fNow
        endif
    elseif bLookAtActive
        akComp.ClearLookAt()
        bLookAtActive = false
        fLastLookAtStartRT = -999.0
    endif
EndFunction

Function TriggerSaySlot(Actor akComp, bool abCombatOrSession = false)
    if akComp == None
        return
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
    if !abCombatOrSession
        if DirectWarmCached == None
            DirectWarmCached = Game.GetFormFromFile(0x0008E5, "PiperCompanionAI.esp") as Topic
        endif
        if DirectApproachCached == None
            DirectApproachCached = Game.GetFormFromFile(0x0008E6, "PiperCompanionAI.esp") as Topic
        endif
        if DirectExprOnlyCached == None
            DirectExprOnlyCached = Game.GetFormFromFile(0x0008E9, "PiperCompanionAI.esp") as Topic
        endif
    endif

    Topic kChosen = None
    int iAckSlot = 0
    int iCue = 0

    bool bPollDirect = false
    if !abCombatOrSession
        if bApproachActive && DirectWarmCached != None
            kChosen = DirectWarmCached
            iAckSlot = 5
            iCue = 1
            bPollDirect = true
        else
            int iStep = iPollStep
            iPollStep += 1
            if iPollStep > 3
                iPollStep = 0
            endif
            int iTargetDirect = 0
            if iStep == 1
                iTargetDirect = iPreferredDirectSlot
            elseif iStep == 3
                int iAlt = iExprPollCounter % 2
                iExprPollCounter += 1
                if iPreferredDirectSlot == 5
                    if iAlt == 0
                        iTargetDirect = 6
                    else
                        iTargetDirect = 9
                    endif
                elseif iPreferredDirectSlot == 6
                    if iAlt == 0
                        iTargetDirect = 5
                    else
                        iTargetDirect = 9
                    endif
                else
                    if iAlt == 0
                        iTargetDirect = 5
                    else
                        iTargetDirect = 6
                    endif
                endif
            endif
            if iTargetDirect == 5 && DirectWarmCached != None
                kChosen = DirectWarmCached
                iAckSlot = 5
                iCue = 1
                bPollDirect = true
            elseif iTargetDirect == 6 && DirectApproachCached != None
                kChosen = DirectApproachCached
                iAckSlot = 6
                iCue = 2
                bPollDirect = true
            elseif iTargetDirect == 9 && DirectExprOnlyCached != None
                kChosen = DirectExprOnlyCached
                iAckSlot = 9
                iCue = 5
                bPollDirect = true
            endif
        endif
    endif

    if !bPollDirect
        kChosen = LipDynamicCached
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
        iAckSlot = iLipSlotIndex
        iCue = 0
    endif

    if kChosen != None
        bOurSayStarted = true
        bSayAckLogged = false
        iLastAckSlot = iAckSlot
        iLastCue = iCue
        fLastOurSayCallRT = Utility.GetCurrentRealTime()
        iOurSaySeq += 1
        akComp.Say(kChosen, None, false, None)
    endif
EndFunction

Function FlushStuckTalking(Actor akComp, float afNow)
    if akComp == None
        return
    endif
    if fLastUnstickRT > 0.0 && afNow >= fLastUnstickRT && (afNow - fLastUnstickRT) < 4.0
        return
    endif
    StopCinematicDialogue(akComp, "unstick", afNow)
    if LipStopCached == None
        LipStopCached = Game.GetFormFromFile(0x0008E4, "PiperCompanionAI.esp") as Topic
    endif
    if LipStopCached != None
        fLastUnstickRT = afNow
        fVanillaTalkStartRT = -999.0
        bWasAISpeaking = false
        bOurSayStarted = false
        bSayAckLogged = false
        sLastBlockState = ""
        akComp.Say(LipStopCached, None, false, None)
        Debug.OpenUserLog("PiperCompanionBridge")
        Debug.TraceUser("PiperCompanionBridge", "[PIPER_VOICE_STATE] state=unstick_talking rt=" + afNow)
    endif
EndFunction

Function PollVoiceDriver(Actor akPlayer, Actor akComp)
    if akPlayer == None || akComp == None
        return
    endif
    float fNow = Utility.GetCurrentRealTime()
    if Utility.IsInMenuMode()
        bWasInMenu = true
        StopCinematicDialogue(akComp, "in_menu", fNow)
        ClearLookAtIfActive(akComp)
        bWasAISpeaking = false
        bOurSayStarted = false
        bSayAckLogged = false
        fVanillaTalkStartRT = -999.0
        fLastSafeCheckRT = -999.0
        EmitVoiceState("in_menu", fNow)
        return
    endif
    if bWasInMenu
        bWasInMenu = false
        fLastSafeCheckRT = -999.0
        EmitVoiceState("menu_exit", fNow)
    endif
    if akComp.IsInDialogueWithPlayer()
        StopCinematicDialogue(akComp, "piper_dialogue", fNow)
        ClearLookAtIfActive(akComp)
        bWasAISpeaking = false
        bOurSayStarted = false
        bSayAckLogged = false
        fVanillaTalkStartRT = -999.0
        bSafeCached = false
        fLastSafeCheckRT = -999.0
        EmitVoiceState("piper_dialogue", fNow)
        return
    endif
    if fLastSafeCheckRT <= 0.0 || fNow < fLastSafeCheckRT || (fNow - fLastSafeCheckRT) >= 1.0
        fLastSafeCheckRT = fNow
        sCachedBlockReason = ComputeSafetyBlockReason(akComp, akPlayer)
        bSafeCached = (sCachedBlockReason == "")
    endif
    if !bSafeCached
        StopCinematicDialogue(akComp, sCachedBlockReason, fNow)
        ClearLookAtIfActive(akComp)
        bWasAISpeaking = false
        bOurSayStarted = false
        bSayAckLogged = false
        fVanillaTalkStartRT = -999.0
        EmitVoiceState(sCachedBlockReason, fNow)
        return
    endif

    bool bInCombatNow = akComp.IsInCombat() || akPlayer.IsInCombat() || akComp.GetCombatState() != 0
    if bApproachActive
        float fApDist = akPlayer.GetDistance(akComp)
        float fApElapsed = fNow - fApproachStartRT
        if bInCombatNow
            StopApproachScene("combat", fNow)
        elseif akPlayer.IsSprinting()
            StopApproachScene("sprint", fNow)
        elseif fApDist <= 210.0
            StopApproachScene("arrived", fNow)
        elseif fApDist > 2600.0
            StopApproachScene("too_far", fNow)
        elseif fApproachStartRT > 0.0 && fNow >= fApproachStartRT && fApElapsed >= 5.5
            StopApproachScene("timeout", fNow)
        elseif fApproachStartRT > 0.0 && fNow >= fApproachStartRT && fApElapsed >= 1.2 && ApproachSceneCached != None && !ApproachSceneCached.IsPlaying()
            StopApproachScene("ended", fNow)
        endif
    endif
    if bCinematicSessionActive || bCinematicCamActive || bSceneSessionActive
        if bInCombatNow
            StopCinematicDialogue(akComp, "combat", fNow)
        elseif akPlayer.IsSprinting() || !IsInSpeechRange(akComp, akPlayer, 1600.0)
            if bCinematicCamActive
                Game.StopDialogueCamera(false, false)
                bCinematicCamActive = false
                Debug.OpenUserLog("PiperCompanionBridge")
                Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=cam_release reason=moved_away rt=" + fNow)
            endif
        elseif fCinematicStartRT > 0.0 && fNow >= fCinematicStartRT && (fNow - fCinematicStartRT) >= 45.0
            StopCinematicDialogue(akComp, "timeout", fNow)
        endif
    endif
    if bSceneSessionActive
        bool bStillPlaying = (DirectReplySceneCached != None && DirectReplySceneCached.IsPlaying())
        float fSceneElapsed = fNow - fCinematicStartRT
        if bStillPlaying || (fCinematicStartRT > 0.0 && fNow >= fCinematicStartRT && fSceneElapsed < 2.5)
            if bStillPlaying && !bCinematicCamActive && !bInCombatNow && !Utility.IsInMenuMode() && !akPlayer.IsInScene() && !akComp.IsInDialogueWithPlayer() && !akPlayer.IsSprinting() && IsInSpeechRange(akComp, akPlayer, 1400.0)
                Game.StartDialogueCameraOrCenterOnTarget(akComp)
                bCinematicCamActive = true
                Debug.OpenUserLog("PiperCompanionBridge")
                Debug.TraceUser("PiperCompanionBridge", "[PIPER_CINEMATIC] state=cam_engaged elapsed=" + fSceneElapsed + " rt=" + fNow)
            endif
            bWasAISpeaking = true
            fVanillaTalkStartRT = -999.0
            return
        endif
        StopCinematicDialogue(akComp, "scene_finished", fNow)
    endif
    if (bLookAtActive || fLastLookAtStartRT > 0.0) && bInCombatNow
        ClearLookAtIfActive(akComp)
    endif
    if bPendingLoadUnstick
        if !akComp.Is3DLoaded()
            return
        endif
        bPendingLoadUnstick = false
        if akComp.IsTalking() && !akComp.IsInDialogueWithPlayer() && !akComp.IsInScene() && !akPlayer.IsInScene()
            FlushStuckTalking(akComp, fNow)
            return
        endif
    endif
    if akComp.IsTalking()
        if bOurSayStarted && fLastOurSayCallRT > 0.0 && fNow >= fLastOurSayCallRT
            float fElapsedSay = fNow - fLastOurSayCallRT
            if fElapsedSay >= 15.0
                FlushStuckTalking(akComp, fNow)
                return
            elseif fElapsedSay >= 0.26 && (bWasAISpeaking || fElapsedSay <= 4.50)
                if !bSayAckLogged
                    bSayAckLogged = true
                    Debug.OpenUserLog("PiperCompanionBridge")
                    Debug.TraceUser("PiperCompanionBridge", "[PIPER_SAY_ACK] slot=" + iLastAckSlot + " seq=" + iOurSaySeq + " drv=2 cue=" + iLastCue + " rt=" + fNow)
                    if iLastAckSlot == 5 || iLastAckSlot == 6 || iLastAckSlot == 9
                        iPreferredDirectSlot = iLastAckSlot
                    endif
                    if iLastCue == 1 && !bSceneSessionActive && !bInCombatNow
                        StartNativeCinematicScene(akComp, akPlayer, fNow, true)
                        return
                    elseif iLastCue == 2 && !bSceneSessionActive && !bInCombatNow
                        StartNativeCinematicScene(akComp, akPlayer, fNow, false)
                        return
                    elseif iLastCue == 5 && !bCinematicSessionActive && !bInCombatNow
                        StartExpressionsOnlyDialogue(akComp, akPlayer, fNow)
                    endif
                endif
                bWasAISpeaking = true
                sLastBlockState = ""
                fVanillaTalkStartRT = -999.0
                UpdateGentleLookAt(akComp, akPlayer)
            endif
        else
            if fVanillaTalkStartRT <= 0.0 || fNow < fVanillaTalkStartRT
                fVanillaTalkStartRT = fNow
            endif
            if !akComp.IsInDialogueWithPlayer() && !akComp.IsInScene() && !akPlayer.IsInScene() && (fNow - fVanillaTalkStartRT) >= 8.0
                FlushStuckTalking(akComp, fNow)
            else
                EmitVoiceState("vanilla_talking", fNow)
            endif
        endif
        return
    endif
    fVanillaTalkStartRT = -999.0
    if bOurSayStarted && fLastOurSayCallRT > 0.0 && fNow >= fLastOurSayCallRT && (fNow - fLastOurSayCallRT) < 0.18
        return
    endif
    sLastBlockState = ""
    bOurSayStarted = false
    if bWasAISpeaking
        bWasAISpeaking = false
        bSayAckLogged = false
        fLastLipEndRT = fNow
    endif
    if (bCinematicSessionActive || bCinematicCamActive || bSceneSessionActive) && fLastLipEndRT > 0.0 && fNow >= fLastLipEndRT && (fNow - fLastLipEndRT) >= 3.2
        StopCinematicDialogue(akComp, "done", fNow)
    endif
    bool bInBurstContinuation = (fLastLipEndRT > 0.0 && fNow >= fLastLipEndRT && (fNow - fLastLipEndRT) < 3.5)
    bool bSkipDirectSlots = bInCombatNow || bCinematicSessionActive || bSceneSessionActive || bInBurstContinuation
    if bInBurstContinuation
        TriggerSaySlot(akComp, bSkipDirectSlots)
        return
    endif
    ClearLookAtIfActive(akComp)
    TriggerSaySlot(akComp, bSkipDirectSlots)
EndFunction

Event OnQuestInit()
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_VOICE_STATE] state=driver_ready drv=2 rt=" + Utility.GetCurrentRealTime())
    Actor kP = Game.GetPlayer()
    if kP != None
        RegisterForRemoteEvent(kP, "OnPlayerLoadGame")
    endif
    EnsureSceneForms()
    StartTimer(0.12, iTimerVoice)
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
    Actor kPiperLoad = GetPiperActor()
    bRestraintSanitized = false
    StopCinematicDialogue(kPiperLoad, "load_game", Utility.GetCurrentRealTime())
    EnsureSceneForms()
    bWasInMenu = false
    bWasAISpeaking = false
    bOurSayStarted = false
    bSayAckLogged = false
    bApproachActive = false
    fApproachStartRT = -999.0
    iExprPollCounter = 0
    iPollStep = 0
    if iPreferredDirectSlot != 5 && iPreferredDirectSlot != 6 && iPreferredDirectSlot != 9
        iPreferredDirectSlot = 5
    endif
    iLastAckSlot = 0
    iLastCue = 0
    fLastSafeCheckRT = -999.0
    bSafeCached = false
    sCachedBlockReason = ""
    sLastBlockState = ""
    fLastBlockEmitRT = -999.0
    bPendingLoadUnstick = true
    fVanillaTalkStartRT = -999.0
    fLastUnstickRT = -999.0
    Debug.OpenUserLog("PiperCompanionBridge")
    Debug.TraceUser("PiperCompanionBridge", "[PIPER_VOICE_STATE] state=driver_ready drv=2 rt=" + Utility.GetCurrentRealTime())
    StartTimer(0.10, iTimerVoice)
EndEvent

Event OnTimer(int aiTimerID)
    if aiTimerID == iTimerVoice
        Actor kPlayer = Game.GetPlayer()
        Actor kPiper = GetPiperActor()
        if kPlayer != None && kPiper != None
            PollVoiceDriver(kPlayer, kPiper)
        endif
        if bWasAISpeaking
            StartTimer(0.10, iTimerVoice)
        elseif bOurSayStarted
            StartTimer(0.09, iTimerVoice)
        else
            StartTimer(0.14, iTimerVoice)
        endif
    endif
EndEvent
