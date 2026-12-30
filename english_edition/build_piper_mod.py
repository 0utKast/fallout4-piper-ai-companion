# -*- coding: utf-8 -*-
"""
Builder for 'Piper Wright (Publick Occurrences) — Generative AI & Voice Companion Expansion' [English Edition]
  - PiperCompanionAI.esp (HEDR v1.0, FormIDs >= 0x01000800, Zero Vanilla Record Overrides)
  - PiperCompanionAI - Main.ba2 (BTDX v1 GNRL: Compiled Papyrus .pex scripts)

Compliance (AGENTS.md):
  - HEDR v1.0 (Universal compatibility: Fallout 4 1.10.163 Pre-Next-Gen/GOG + 1.10.980+ Next-Gen/AE)
  - BA2 v1 (GNRL v1)
  - Zero Creation Club, DLC, or F4SE dependencies (Only Fallout4.esm)
  - Zero edits to vanilla Piper (0x00002F1E / 0x00002F1F) for 100% compatibility with appearance & quest mods
"""

import os
import struct
import subprocess
import tempfile
import zlib

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
FO4_ROOT = r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4"
FO4_DATA_DIR = os.path.join(FO4_ROOT, "Data")
FO4_ESM_PATH = os.path.join(FO4_DATA_DIR, "Fallout4.esm")
PAPYRUS_COMPILER = os.path.join(FO4_ROOT, "Papyrus Compiler", "PapyrusCompiler.exe")

PAPYRUS_SRC_DIR = os.path.join(THIS_DIR, "papyrus_src")
PAPYRUS_OUT_DIR = os.path.join(THIS_DIR, "papyrus_out")
BUILD_OUT_DIR = os.path.join(THIS_DIR, "build_out")

ESP_NAME = "PiperCompanionAI.esp"
BA2_NAME = "PiperCompanionAI - Main.ba2"


def pack_sub(st: str, val_bytes: bytes) -> bytes:
    b_st = st.encode("ascii")
    n = len(val_bytes)
    if n <= 0xFFFF:
        return struct.pack("<4sH", b_st, n) + val_bytes
    return b"XXXX\x04\x00" + struct.pack("<I4sH", n, b_st, 0) + val_bytes


def pack_zstr(st: str, text: str) -> bytes:
    return pack_sub(st, text.encode("utf-8") + b"\x00")


def pack_record(
    rt: str,
    fid: int,
    body_bytes: bytes,
    flags: int = 0,
    fver: int = 131,
    v2: int = 0,
) -> bytes:
    return (
        struct.pack(
            "<4sIIIIHH",
            rt.encode("ascii"),
            len(body_bytes),
            flags,
            fid,
            0,
            fver,
            v2,
        )
        + body_bytes
    )


def pack_grup_top(label: bytes, records_bytes: bytes) -> bytes:
    return (
        b"GRUP"
        + struct.pack("<I4sIII", 24 + len(records_bytes), label, 0, 0, 0)
        + records_bytes
    )


def build_simple_vmad(script_name: str, props: list[tuple[str, int]] | None = None) -> bytes:
    sname = script_name.encode("ascii")
    props = props or []
    prop_bytes = bytearray()
    for pname, pfid in props:
        pb = pname.encode("ascii")
        prop_bytes.extend(struct.pack("<H", len(pb)) + pb)
        prop_bytes.extend(struct.pack("<BBHHI", 1, 1, 0, 0xFFFF, pfid))
    return (
        struct.pack("<HHHH", 6, 2, 1, len(sname))
        + sname
        + struct.pack("<BH", 0, len(props))
        + bytes(prop_bytes)
    )


def _ba2_crc32(data: bytes) -> int:
    crc = 0
    for b in data:
        c = (crc ^ b) & 0xFF
        for _ in range(8):
            c = (c >> 1) ^ 0xEDB88320 if (c & 1) else (c >> 1)
        crc = (crc >> 8) ^ c
    return crc


def _prepare_papyrus_x86_runtime(temp_dir: str) -> bool:
    syswow = r"C:\Windows\SysWOW64"
    if os.path.isfile(os.path.join(syswow, "msvcr110.dll")) and os.path.isfile(
        os.path.join(syswow, "msvcp110.dll")
    ):
        return False
    vcredist_x86 = os.path.join(
        os.path.dirname(FO4_ROOT),
        "Steamworks Shared",
        "_CommonRedist",
        "vcredist",
        "2012",
        "vcredist_x86.exe",
    )
    if not os.path.isfile(vcredist_x86):
        return False
    with open(vcredist_x86, "rb") as f:
        data = f.read()
    off, cabs = 0, []
    while True:
        idx = data.find(b"MSCF\x00\x00\x00\x00", off)
        if idx < 0:
            break
        cb = struct.unpack_from("<I", data, idx + 8)[0]
        cabs.append((cb, idx))
        off = idx + 8
    if not cabs:
        return False
    cb_max, idx_max = max(cabs)
    outer_cab = os.path.join(temp_dir, "outer.cab")
    with open(outer_cab, "wb") as f:
        f.write(data[idx_max : idx_max + cb_max])
    subprocess.check_call(["expand.exe", outer_cab, "-F:a2", temp_dir], stdout=subprocess.DEVNULL)
    a2_cab = os.path.join(temp_dir, "a2")
    for src_entry, dst_dll in (
        ("F_CENTRAL_msvcr110_x86", "msvcr110.dll"),
        ("F_CENTRAL_msvcp110_x86", "msvcp110.dll"),
    ):
        subprocess.check_call(["expand.exe", a2_cab, f"-F:{src_entry}", temp_dir], stdout=subprocess.DEVNULL)
        os.replace(os.path.join(temp_dir, src_entry), os.path.join(temp_dir, dst_dll))
    return True


def compile_papyrus_scripts() -> None:
    os.makedirs(PAPYRUS_OUT_DIR, exist_ok=True)
    base_scripts = os.path.join(FO4_DATA_DIR, "Scripts", "Source", "Base")
    cmd = [
        PAPYRUS_COMPILER,
        PAPYRUS_SRC_DIR,
        "-f=Institute_Papyrus_Flags.flg",
        f"-i={base_scripts};{PAPYRUS_SRC_DIR}",
        f"-o={PAPYRUS_OUT_DIR}",
        "-a",
    ]
    with tempfile.TemporaryDirectory() as rt_dir:
        env = {**os.environ, "COMPLUS_OnlyUseLatestCLR": "1"}
        if _prepare_papyrus_x86_runtime(rt_dir):
            env["PATH"] = rt_dir + os.pathsep + env.get("PATH", "")
        subprocess.run(cmd, check=True, env=env)
    print("[Papyrus] Compiled 6 Piper scripts into papyrus_out/.")


def build_ba2_archive(dst_ba2: str, file_map: dict[str, str]) -> None:
    entries = []
    names = []
    payloads = []

    for norm_key in sorted(file_map.keys()):
        src_path = file_map[norm_key]
        with open(src_path, "rb") as rf:
            raw_bytes = rf.read()
        norm_bs = norm_key.replace("/", "\\")
        dir_part, base_part = norm_bs.rsplit("\\", 1)
        stem_part, ext_part = base_part.rsplit(".", 1)
        ext_bytes = ext_part.lower().encode("ascii")[:4].ljust(4, b"\x00")
        entries.append([
            _ba2_crc32(stem_part.lower().encode("ascii")),
            ext_bytes,
            _ba2_crc32(dir_part.lower().encode("ascii")),
            1048832,
            0,
            0,
            len(raw_bytes),
            0xBAADF00D,
        ])
        names.append(norm_bs)
        payloads.append(raw_bytes)

    cur_offset = 24 + 36 * len(entries)
    for i in range(len(entries)):
        entries[i][4] = cur_offset
        cur_offset += len(payloads[i])
    name_tbl_offset = cur_offset

    with open(dst_ba2, "wb") as wf:
        wf.write(b"BTDX")
        wf.write(struct.pack("<I4sIQ", 1, b"GNRL", len(entries), name_tbl_offset))
        for e in entries:
            wf.write(struct.pack("<I4sIIQIII", *e))
        for p in payloads:
            wf.write(p)
        for name in names:
            nb = name.encode("utf-8")
            wf.write(struct.pack("<H", len(nb)) + nb)

    print(f"[BA2 GNRL v1] {BA2_NAME} built successfully: {dst_ba2} ({len(entries)} packaged files)")


def extract_esm_templates() -> dict:
    needed_records = {
        (b"MGEF", 0x00106E53): "mgef_self_script",
        (b"ALCH", 0x0004F4A6): "alch_stealthboy",
    }
    found: dict = {}

    with open(FO4_ESM_PATH, "rb") as f:
        data = f.read()

    p = 0
    n = len(data)
    while p < n and len(found) < len(needed_records):
        rt = data[p : p + 4]
        if rt == b"GRUP":
            p += 24
            continue
        sz, fl, fid, _rev, fver, v2 = struct.unpack("<IIIIHH", data[p + 4 : p + 24])
        if (rt, fid) in needed_records:
            body = data[p + 24 : p + 24 + sz]
            if fl & 0x00040000:
                body = zlib.decompress(body[4:])
            found[needed_records[(rt, fid)]] = (fl & ~0x00040000, fver, v2, body)
        p += 24 + sz

    return found


def build_esp_file(tpl: dict, dst_esp: str) -> None:
    _, _, _, mgef_raw = tpl["mgef_self_script"]

    def make_cmd_mgef(
        new_fid: int, edid: str, full_name: str, script_name: str, alch_fid: int
    ) -> bytes:
        vmad_b = build_simple_vmad(
            script_name,
            [("PiperQuest", 0x01000800), ("CommandPotion", alch_fid)],
        )
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        subs.extend(pack_sub("VMAD", vmad_b))
        subs.extend(pack_zstr("FULL", full_name))
        sp_m = 0
        while sp_m + 6 <= len(mgef_raw):
            st_m = mgef_raw[sp_m : sp_m + 4].decode("ascii", "ignore")
            ss_m = struct.unpack_from("<H", mgef_raw, sp_m + 4)[0]
            if st_m in ("EDID", "VMAD", "FULL", "DNAM"):
                pass
            else:
                subs.extend(mgef_raw[sp_m : sp_m + 6 + ss_m])
            sp_m += 6 + ss_m
        subs.extend(pack_zstr("DNAM", ""))
        return pack_record("MGEF", new_fid, bytes(subs))

    grup_mgef = pack_grup_top(
        b"MGEF",
        make_cmd_mgef(
            0x01000850,
            "MgefPiperCmdChat",
            "Piper Command: Open In-Game Pip-Boy Chat HUD",
            "PiperCmdChatScript",
            0x01000840,
        )
        + make_cmd_mgef(
            0x01000851,
            "MgefPiperCmdAsk",
            "Piper Command: Ask What's the Scoop?",
            "PiperCmdAskScript",
            0x01000841,
        )
        + make_cmd_mgef(
            0x01000852,
            "MgefPiperCmdStory",
            "Piper Command: Publick Occurrences & Commonwealth Stories",
            "PiperCmdStoryScript",
            0x01000842,
        )
        + make_cmd_mgef(
            0x01000853,
            "MgefPiperCmdSummon",
            "Piper Command: Call Piper Here",
            "PiperCmdSummonScript",
            0x01000843,
        ),
    )

    _, alch_fver, alch_v2, alch_raw = tpl["alch_stealthboy"]

    def make_cmd_alch(
        new_fid: int, edid: str, full_name: str, desc_txt: str, mgef_fid: int
    ) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        sp_al = 0
        wrote_ef = False
        while sp_al + 6 <= len(alch_raw):
            st_al = alch_raw[sp_al : sp_al + 4].decode("ascii", "ignore")
            ss_al = struct.unpack_from("<H", alch_raw, sp_al + 4)[0]
            if st_al in ("EDID", "EFID", "EFIT"):
                if not wrote_ef and st_al == "EFID":
                    subs.extend(pack_sub("EFID", struct.pack("<I", mgef_fid)))
                    subs.extend(pack_sub("EFIT", struct.pack("<fII", 0.0, 0, 1)))
                    wrote_ef = True
            elif st_al == "FULL":
                subs.extend(pack_zstr("FULL", full_name))
            elif st_al == "DESC":
                subs.extend(pack_zstr("DESC", desc_txt))
            elif st_al == "DATA":
                subs.extend(pack_sub("DATA", struct.pack("<f", 0.0)))
            elif st_al == "ENIT":
                subs.extend(pack_sub("ENIT", struct.pack("<iIIII", 0, 0x00010001, 0, 0, 0x000F47A1)))
            else:
                subs.extend(alch_raw[sp_al : sp_al + 6 + ss_al])
            sp_al += 6 + ss_al
        return pack_record("ALCH", new_fid, bytes(subs), fver=alch_fver, v2=alch_v2)

    grup_alch = pack_grup_top(
        b"ALCH",
        make_cmd_alch(
            0x01000840,
            "AlchPiperCmdChat",
            "[Piper] 0. Live Chat (Keyboard / HUD)",
            "Assign to Favorites (Q) or press F8 anytime to open the movable Pip-Boy Comms HUD and talk freely with Piper Wright.",
            0x01000850,
        )
        + make_cmd_alch(
            0x01000841,
            "AlchPiperCmdAsk",
            "[Piper] 1. Ask: What's the Scoop?",
            "Assign to Favorites (Q). Prompts Piper Wright to share her investigative reporter's take on your current location and situation.",
            0x01000851,
        )
        + make_cmd_alch(
            0x01000842,
            "AlchPiperCmdStory",
            "[Piper] 2. Chat: Publick Occurrences & Past",
            "Assign to Favorites (Q). Asks Piper Wright to share a story about founding Publick Occurrences, her sister Nat, Captain Mayburn, or Commonwealth history.",
            0x01000852,
        )
        + make_cmd_alch(
            0x01000843,
            "AlchPiperCmdSummon",
            "[Piper] 3. Call Piper to Your Side",
            "Assign to Favorites (Q). Moves Piper Wright directly to your current position if she falls behind.",
            0x01000853,
        ),
    )

    q_vmad = build_simple_vmad(
        "PiperCompanionSensorScript",
        [
            ("CmdChatItem", 0x01000840),
            ("CmdAskItem", 0x01000841),
            ("CmdStoryItem", 0x01000842),
            ("CmdSummonItem", 0x01000843),
        ],
    )
    q_subs = (
        pack_zstr("EDID", "PiperCompanionAIQuest")
        + pack_sub("VMAD", q_vmad)
        + pack_zstr("FULL", "Piper Wright — Publick Occurrences AI Bridge")
        + pack_sub("DNAM", bytes.fromhex("11015f000000000007000000"))
        + pack_sub("NEXT", b"")
    )
    qust_rec = pack_record("QUST", 0x01000800, q_subs)

    vq_vmad = build_simple_vmad("PiperVoiceDriverScript")
    vq_subs = (
        pack_zstr("EDID", "PiperVoiceDriverQuest")
        + pack_sub("VMAD", vq_vmad)
        + pack_zstr("FULL", "Piper Wright — Dedicated 3D Voice Driver")
        + pack_sub("DNAM", bytes.fromhex("01015f000000000007000000"))
        + pack_sub("NEXT", b"")
        + pack_sub("ANAM", struct.pack("<I", 0))
    )
    voice_qust_rec = pack_record("QUST", 0x01000801, vq_subs)

    def make_lip_kywd(kywd_fid: int, kywd_edid: str) -> bytes:
        k_subs = (
            pack_zstr("EDID", kywd_edid)
            + pack_sub("CNAM", bytes.fromhex("ffffff00"))
            + pack_sub("TNAM", struct.pack("<I", 0x0B))
            + pack_zstr("FULL", " ")
        )
        return pack_record("KYWD", kywd_fid, k_subs)

    grup_kywd = pack_grup_top(
        b"KYWD",
        make_lip_kywd(0x010008C0, "KywdPiperLipSyncDynamic")
        + make_lip_kywd(0x010008C1, "KywdPiperLipSyncShort")
        + make_lip_kywd(0x010008C2, "KywdPiperLipSyncLong")
        + make_lip_kywd(0x010008C3, "KywdPiperLipSyncAlt")
        + make_lip_kywd(0x010008C4, "KywdPiperLipSyncStop")
        + make_lip_kywd(0x010008C5, "KywdPiperDirectWarm")
        + make_lip_kywd(0x010008C6, "KywdPiperDirectSarcastic")
        + make_lip_kywd(0x010008C7, "KywdPiperDirectAngry")
        + make_lip_kywd(0x010008C8, "KywdPiperDirectConcerned")
        + make_lip_kywd(0x010008C9, "KywdPiperDirectExprOnly"),
    )

    def make_lip_branch_dial_and_info(
        dlbr_fid: int,
        dlbr_edid: str,
        dial_fid: int,
        dial_edid: str,
        info_fid: int,
        kywd_fid: int,
        emotion_fid: int = 0x000C866F,
    ) -> bytes:
        dlbr_subs = (
            pack_zstr("EDID", dlbr_edid)
            + pack_sub("QNAM", struct.pack("<I", 0x01000800))
            + pack_sub("TNAM", struct.pack("<I", 0))
            + pack_sub("DNAM", struct.pack("<I", 1))
            + pack_sub("SNAM", struct.pack("<I", dial_fid))
        )
        dlbr_r = pack_record("DLBR", dlbr_fid, dlbr_subs)
        dial_subs = (
            pack_zstr("EDID", dial_edid)
            + pack_zstr("FULL", " ")
            + pack_sub("PNAM", struct.pack("<f", 95.0))
            + pack_sub("BNAM", struct.pack("<I", dlbr_fid))
            + pack_sub("QNAM", struct.pack("<I", 0x01000800))
            + pack_sub("KNAM", struct.pack("<I", kywd_fid))
            + pack_sub("DATA", bytes([0x00, 0x00, 0x00, 0x00]))
            + pack_sub("SNAM", b"CUST")
            + pack_sub("TIFC", struct.pack("<I", 1))
        )
        dial_r = pack_record("DIAL", dial_fid, dial_subs)
        # Fallout 4 (fver=131) requires a 20-byte TRDA subrecord (4B Emotion + 1B RespNum + 5B Flags + 2B Cam + 8B Alias=-1)
        trda_bytes = struct.pack("<I", emotion_fid) + bytes.fromhex("0100000000010000ffffffffffffffff")
        # Speaker condition CTDA: GetIsID(0x00002F1E / EncPiper) == 1.0
        ctda_piper = bytes.fromhex("001d000a0000803f4800b9261e2f0000000000000000000000000000ffffffff")
        info_subs = (
            pack_sub("ENAM", bytes.fromhex("02000000"))
            + pack_sub("TRDA", trda_bytes)
            + pack_zstr("NAM1", "")
            + pack_sub("NAM2", b"\x00")
            + pack_sub("NAM3", b"\x00")
            + pack_sub("NAM4", b"\x00")
            + pack_sub("NAM9", bytes.fromhex("80569e67949fcf01"))
            + pack_sub("CTDA", ctda_piper)
            + pack_sub("ONAM", struct.pack("<I", 0x0010F216))  # SOMDialogue3D4000 (full 3D vol to 5.7m, gentle rolloff to 85.7m, 0 dB static attn)
            + pack_sub("NAM0", b"\x00")
            + pack_sub("INAM", struct.pack("<I", 1))
        )
        info_r = pack_record("INFO", info_fid, info_subs)
        info_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(info_r), dial_fid, 7, 0, 0) + info_r
        return dlbr_r + dial_r + info_grup

    q_children = (
        make_lip_branch_dial_and_info(0x010008DE, "PiperLipSyncBranchDyn", 0x010008E0, "TopicPiperLipSyncDynamic", 0x010008F0, 0x010008C0)
        + make_lip_branch_dial_and_info(0x010008DB, "PiperLipSyncBranchShort", 0x010008E1, "TopicPiperLipSyncShort", 0x010008F1, 0x010008C1)
        + make_lip_branch_dial_and_info(0x010008DC, "PiperLipSyncBranchLong", 0x010008E2, "TopicPiperLipSyncLong", 0x010008F2, 0x010008C2)
        + make_lip_branch_dial_and_info(0x010008DD, "PiperLipSyncBranchAlt", 0x010008E3, "TopicPiperLipSyncAlt", 0x010008F3, 0x010008C3)
        + make_lip_branch_dial_and_info(0x010008DF, "PiperLipSyncBranchStop", 0x010008E4, "TopicPiperLipSyncStop", 0x010008F4, 0x010008C4)
        + make_lip_branch_dial_and_info(0x01000905, "PiperDirectBranchWarm", 0x010008E5, "TopicPiperDirectWarm", 0x010008F5, 0x010008C5, emotion_fid=0x000FA847)
        + make_lip_branch_dial_and_info(0x01000906, "PiperDirectBranchSarcastic", 0x010008E6, "TopicPiperDirectSarcastic", 0x010008F6, 0x010008C6, emotion_fid=0x000FA84E)
        + make_lip_branch_dial_and_info(0x01000907, "PiperDirectBranchAngry", 0x010008E7, "TopicPiperDirectAngry", 0x010008F7, 0x010008C7, emotion_fid=0x000FA84A)
        + make_lip_branch_dial_and_info(0x01000908, "PiperDirectBranchConcerned", 0x010008E8, "TopicPiperDirectConcerned", 0x010008F8, 0x010008C8, emotion_fid=0x000FA84C)
        + make_lip_branch_dial_and_info(0x01000909, "PiperDirectBranchExprOnly", 0x010008E9, "TopicPiperDirectExprOnly", 0x010008F9, 0x010008C9, emotion_fid=0x00198BC6)
    )
    q_children_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(q_children), 0x01000800, 10, 0, 0) + q_children

    # v2.5.0: Brand-new Start Game Enabled quest (0x01000802) with non-reserving Alias_Piper
    # and native 1-phase non-PlayerDialogue SCEN (0x01000920) -> DIAL (0x01000910) -> INFO (0x01000911).
    # Keeping it in a new quest guarantees existing saves (.fos) initialize cleanly without resetting 0800/0801.
    sq_subs = (
        pack_zstr("EDID", "PiperCinematicSceneQuest")
        + pack_zstr("FULL", "Piper Wright — Native Direct-Reply Scene Controller")
        + pack_sub("DNAM", bytes.fromhex("01015f000000000007000000"))
        + pack_sub("NEXT", b"")
        + pack_sub("ANAM", struct.pack("<I", 1))
        + pack_sub("ALST", struct.pack("<I", 0))
        + pack_zstr("ALID", "Alias_Piper")
        + pack_sub("FNAM", struct.pack("<I", 0x0000008A))  # Optional | AllowDisabled | AllowReserved
        + pack_sub("ALUA", struct.pack("<I", 0x00002F1E))  # EncPiper unique actor
        + pack_sub("VTCK", struct.pack("<I", 0))
        + pack_sub("ALED", b"")
    )
    scene_qust_rec = pack_record("QUST", 0x01000802, sq_subs)

    ctda_piper_scen = bytes.fromhex("001d000a0000803f4800b9261e2f0000000000000000000000000000ffffffff")
    sc_dial_subs = (
        pack_sub("PNAM", struct.pack("<f", 50.0))
        + pack_sub("QNAM", struct.pack("<I", 0x01000802))
        + pack_sub("DATA", bytes.fromhex("00021000"))
        + pack_sub("SNAM", b"SCEN")
        + pack_sub("TIFC", struct.pack("<I", 1))
    )
    sc_dial_rec = pack_record("DIAL", 0x01000910, sc_dial_subs, fver=111, v2=1)
    sc_trda = struct.pack("<I", 0xFFFFFFFF) + bytes.fromhex("0100000000010000ffffffffffffffff")
    sc_info_subs = (
        pack_sub("ENAM", struct.pack("<I", 0))
        + pack_sub("TRDA", sc_trda)
        + pack_zstr("NAM1", "")
        + pack_sub("NAM2", b"\x00")
        + pack_sub("NAM3", b"\x00")
        + pack_sub("NAM4", b"\x00")
        + pack_sub("NAM9", bytes.fromhex("80569e67949fcf01"))
        + pack_sub("CTDA", ctda_piper_scen)
        + pack_sub("ONAM", struct.pack("<I", 0x0010F216))  # SOMDialogue3D4000
        + pack_sub("NAM0", b"\x00")
        + pack_sub("INAM", struct.pack("<I", 1))
    )
    sc_info_rec = pack_record("INFO", 0x01000911, sc_info_subs, fver=131, v2=3)
    sc_dial_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(sc_info_rec), 0x01000910, 7, 0, 0) + sc_info_rec

    sc_subs = (
        pack_zstr("EDID", "PiperDirectReplyScene")
        + pack_sub("FNAM", struct.pack("<I", 0x00000004))  # StopOnQuestEnd only (Interruptable OFF so stray Say() cannot cut off mid-line)
        + pack_sub("HNAM", b"")
        + pack_sub("NAM0", b"\x00")
        + pack_sub("NEXT", b"")
        + pack_sub("NEXT", b"")
        + pack_sub("WNAM", struct.pack("<I", 350))
        + pack_sub("HNAM", b"")
        + pack_sub("ALID", struct.pack("<I", 0))
        + pack_sub("LNAM", struct.pack("<I", 0x00000004))  # Match COMPiperTalk_TalkScene 0x001A692A
        + pack_sub("DNAM", struct.pack("<I", 0x0000000A))
        + pack_sub("ANAM", struct.pack("<H", 0))  # Action type 0: Dialogue
        + pack_sub("NAM0", b"\x00")
        + pack_sub("ALID", struct.pack("<I", 0))
        + pack_sub("INAM", struct.pack("<I", 1))
        + pack_sub("FNAM", struct.pack("<I", 0x00028000))  # Camera Speaker Target | Headtrack Player
        + pack_sub("SNAM", struct.pack("<I", 0))
        + pack_sub("ENAM", struct.pack("<I", 0))
        + pack_sub("DATA", struct.pack("<I", 0x01000910))
        + pack_sub("DMAX", struct.pack("<f", 10.0))
        + pack_sub("DMIN", struct.pack("<f", 1.0))
        + pack_sub("ANAM", b"")
        + pack_sub("ANAM", struct.pack("<H", 1))  # Action type 1: Package
        + pack_sub("NAM0", b"\x00")
        + pack_sub("ALID", struct.pack("<I", 0))
        + pack_sub("INAM", struct.pack("<I", 2))
        + pack_sub("SNAM", struct.pack("<I", 0))
        + pack_sub("ENAM", struct.pack("<I", 0))
        + pack_sub("PNAM", struct.pack("<I", 0x00019AA2))  # DefaultStayAtSelfScene (from COMPiperTalk_TalkScene)
        + pack_sub("ANAM", b"")
        + pack_sub("PNAM", struct.pack("<I", 0x01000802))
        + pack_sub("INAM", struct.pack("<I", 2))
        + pack_sub("VNAM", struct.pack("<4I", 3, 3, 3, 3))
        + pack_sub("XNAM", struct.pack("<I", 0))
    )
    sc_rec = pack_record("SCEN", 0x01000920, sc_subs, fver=131, v2=3)

    # v2.5.2: Parallel Walk-Up Approach Scene (0x01000921) using vanilla DefaultApproachPlayer (0x0019CE64)
    # Triggered via Slot 6 (000008F6_1.fuz) at t=0s while LLM/TTS/.fuz generate in parallel.
    ap_subs = (
        pack_zstr("EDID", "PiperApproachScene")
        + pack_sub("FNAM", struct.pack("<I", 0x00000004))  # StopOnQuestEnd (non-interruptable so FollowersScript cannot abort walk-up)
        + pack_sub("HNAM", b"")
        + pack_sub("NAM0", b"\x00")
        + pack_sub("NEXT", b"")
        + pack_sub("NEXT", b"")
        + pack_sub("WNAM", struct.pack("<I", 350))
        + pack_sub("HNAM", b"")
        + pack_sub("ALID", struct.pack("<I", 0))
        + pack_sub("LNAM", struct.pack("<I", 0x00000004))
        + pack_sub("DNAM", struct.pack("<I", 0x0000000A))
        + pack_sub("ANAM", struct.pack("<H", 1))  # Action type 1: Package
        + pack_sub("NAM0", b"\x00")
        + pack_sub("ALID", struct.pack("<I", 0))
        + pack_sub("INAM", struct.pack("<I", 1))
        + pack_sub("FNAM", struct.pack("<I", 0x00080000))
        + pack_sub("SNAM", struct.pack("<I", 0))
        + pack_sub("ENAM", struct.pack("<I", 0))
        + pack_sub("PNAM", struct.pack("<I", 0x0019CE64))  # DefaultApproachPlayer (~200u)
        + pack_sub("ANAM", b"")
        + pack_sub("PNAM", struct.pack("<I", 0x01000802))
        + pack_sub("INAM", struct.pack("<I", 1))
        + pack_sub("VNAM", struct.pack("<4I", 3, 3, 3, 3))
        + pack_sub("XNAM", struct.pack("<I", 0))
    )
    ap_rec = pack_record("SCEN", 0x01000921, ap_subs, fver=131, v2=3)
    sq_children = sc_dial_rec + sc_dial_grup + sc_rec + ap_rec
    sq_children_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(sq_children), 0x01000802, 10, 0, 0) + sq_children

    grup_qust = pack_grup_top(
        b"QUST",
        qust_rec + q_children_grup + voice_qust_rec + scene_qust_rec + sq_children_grup,
    )

    sndr_lip_subs = (
        pack_zstr("EDID", "SNDR_Piper_AILipTrigger")
        + pack_sub("CNAM", bytes.fromhex("0a54ef1e"))
        + pack_sub("GNAM", struct.pack("<I", 0x000172A1))
        + pack_zstr("ANAM", "Data\\Sound\\FX\\PiperCompanionAI\\ai_lip_active.wav")
        + pack_sub("ONAM", struct.pack("<I", 0x000D78B8))
        + pack_sub("LNAM", bytes.fromhex("00000000"))
        + pack_sub("BNAM", bytes.fromhex("00008000b004"))
    )
    soun_lip_subs = (
        pack_zstr("EDID", "SOUN_Piper_AILipTrigger")
        + pack_sub("OBND", bytes.fromhex("e5ffe5fff4ff1b001b000c00"))
        + pack_sub("SDSC", struct.pack("<I", 0x010008D0))
    )
    grup_sndr = pack_grup_top(b"SNDR", pack_record("SNDR", 0x010008D0, sndr_lip_subs))
    grup_soun = pack_grup_top(b"SOUN", pack_record("SOUN", 0x010008D5, soun_lip_subs))

    all_grups = grup_kywd + grup_mgef + grup_alch + grup_sndr + grup_soun + grup_qust

    def count_esp_items(buf: bytes, s: int, e: int) -> int:
        cnt = 0
        q = s
        while q < e:
            rt_b = buf[q : q + 4]
            sz_b = struct.unpack_from("<I", buf, q + 4)[0]
            cnt += 1
            if rt_b == b"GRUP":
                cnt += count_esp_items(buf, q + 24, q + sz_b)
                q += sz_b
            else:
                q += 24 + sz_b
        return cnt

    total_items = count_esp_items(all_grups, 0, len(all_grups))
    tes4_subs = (
        pack_sub("HEDR", struct.pack("<fII", 1.0, total_items, 0x00000940))
        + pack_zstr("CNAM", "OutKast & Antigravity")
        + pack_zstr(
            "SNAM",
            "Piper Wright (Publick Occurrences) — 100% Local Generative AI & Voice Companion Expansion for Fallout 4 (Ollama / KoboldCpp + Kokoro-ONNX). Non-invasive Vanilla Companion Bridge.",
        )
        + pack_zstr("MAST", "Fallout4.esm")
        + pack_sub("DATA", struct.pack("<Q", 0))
    )
    tes4_rec = pack_record("TES4", 0, tes4_subs)

    os.makedirs(os.path.dirname(dst_esp), exist_ok=True)
    with open(dst_esp, "wb") as wf:
        wf.write(tes4_rec + all_grups)
    import sys as _sys
    _ws_root = r"c:\proyectos_python\Mods_Fallout"
    if _ws_root not in _sys.path:
        _sys.path.insert(0, _ws_root)
    from fo4_esp_sanitizer import sanitize_esp as _sanitize_esp
    _san_stats = _sanitize_esp(dst_esp)
    print(f"[Sanitizer] {ESP_NAME}: {_san_stats}")

    print(
        f"[ESP HEDR v1.0] {ESP_NAME} built successfully: {dst_esp} ({len(tes4_rec) + len(all_grups)} bytes, {total_items} records/groups)"
    )


def main() -> None:
    os.makedirs(BUILD_OUT_DIR, exist_ok=True)
    compile_papyrus_scripts()

    ba2_files: dict[str, str] = {}
    for fn in sorted(os.listdir(PAPYRUS_OUT_DIR)):
        if fn.endswith(".pex"):
            src_pex = os.path.join(PAPYRUS_OUT_DIR, fn)
            ba2_key = f"scripts\\{fn.lower()}"
            ba2_files[ba2_key] = src_pex
            print(f"  [Script] Packaged: {fn}")

    # Note: .fuz voice files are intentionally distributed ONLY as loose files in
    # Sound/Voice/PiperCompanionAI.esp/NPCFPiper/ (never inside the .ba2 archive)
    # so Fallout 4's BSResource::Archive2 never caches or shadows live FaceFX .fuz updates.

    tpl = extract_esm_templates()
    staged_esp = os.path.join(BUILD_OUT_DIR, ESP_NAME)
    staged_ba2 = os.path.join(BUILD_OUT_DIR, BA2_NAME)

    build_esp_file(tpl, staged_esp)
    build_ba2_archive(staged_ba2, ba2_files)
    print("\n'Piper Wright (Publick Occurrences) — Generative AI Companion' built successfully in build_out/!")


if __name__ == "__main__":
    main()
