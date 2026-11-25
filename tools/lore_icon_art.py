#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable, named-object overlays for the illustrated fan-theme icon banks.

These replace individual 4x4 atlas cells; untouched cells keep their independent
illustrations. ImageMagick is an optional authoring dependency only. Runtime and
normal theme builds use the retained PNG overlays, never an SVG interpreter.
"""

import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]

# Objects are drawn in a 128px cell. Their named identity is kept separate from
# the interface function assigned to the cell; no claim of an in-world UI is made.
MASK = """<path d="M12 30L42 46L64 39L86 46L116 30L105 83L83 96L64 77L45 96L23 83Z" fill="#f8efd8"/>
<path d="M26 54L49 59L43 73L29 70ZM102 54L79 59L85 73L99 70Z" fill="#202029"/>
<path d="M16 34L37 51M112 34L91 51" fill="none" stroke="#d74739" stroke-width="4"/>"""
CALLING_CARD = """<path d="M15 22L111 16L114 104L18 112Z" fill="#f4ead2"/>
<path d="M25 35H102V82H25Z" fill="#272535"/>
<path d="M30 43L49 51L64 46L79 51L98 43L89 71L77 76L64 65L51 76L39 71Z" fill="#f4ead2"/>
<path d="M42 54L54 57L48 64ZM86 54L74 57L80 64Z" fill="#272535"/>
<path d="M30 94H75M30 100H63" stroke="#c33c34" stroke-width="3"/>"""
NAV_PHONE = """<rect x="32" y="8" width="65" height="112" rx="8" fill="#252937"/>
<rect x="38" y="21" width="53" height="84" rx="2" fill="#d94b42"/>
<path d="M43 60Q64 33 86 60Q65 86 43 60Z" fill="#f6ebd4"/>
<ellipse cx="65" cy="60" rx="8" ry="15" fill="#252937"/><path d="M55 14H74" stroke="#e8d7b8" stroke-width="2"/>
<circle cx="65" cy="113" r="2" fill="#e8d7b8"/>"""
MORGANA = """<path d="M25 55L22 16L50 36Q65 29 79 36L107 16L103 60Q112 96 65 105Q18 98 25 55Z" fill="#222931"/>
<path d="M34 64Q49 45 64 61Q80 45 95 64L91 83Q65 103 37 84Z" fill="#f4f1df"/>
<path d="M40 64Q49 56 57 65Q51 79 41 74ZM89 64Q80 56 72 65Q78 79 88 74Z" fill="#354854"/>
<ellipse cx="49" cy="67" rx="4" ry="7" fill="#67b6d3"/><ellipse cx="80" cy="67" rx="4" ry="7" fill="#67b6d3"/>
<path d="M61 80L68 80L65 84Z" fill="#273036"/><path d="M45 101L83 101L68 123L61 113L43 121Z" fill="#e5bd4f"/>"""
COFFEE = """<ellipse cx="62" cy="102" rx="48" ry="10" fill="#e8ddc5"/>
<path d="M91 46Q121 40 112 69Q106 82 93 79" fill="none" stroke="#e8ddc5" stroke-width="8"/>
<path d="M28 43H96L91 88Q66 108 36 88Z" fill="#e8ddc5"/>
<ellipse cx="62" cy="43" rx="34" ry="10" fill="#544036"/>
<path d="M49 23Q42 15 49 7M72 24Q80 17 72 9" fill="none" stroke="#aeb6b6" stroke-width="2"/>"""
EVA01 = """<path d="M33 48L48 32L64 9L79 34L99 46L101 86L79 111L64 118L45 108L27 83Z" fill="#705081"/>
<path d="M58 40L64 9L69 42L64 56Z" fill="#95bb65"/>
<path d="M31 48L49 59L46 75L30 71ZM96 48L79 59L82 75L99 71Z" fill="#a1c86b"/>
<path d="M39 60L54 65L49 71L37 68ZM89 60L74 65L79 71L91 68Z" fill="#efe6bf"/>
<path d="M44 87L64 81L85 87L75 108L64 115L52 108Z" fill="#37383f"/>
<path d="M49 90L59 94L65 91L71 94L81 90" fill="none" stroke="#e2c9ab" stroke-width="2"/>
<path d="M25 48L18 35L18 82L29 92M102 48L111 35L111 82L100 92" fill="#4e3d60"/>"""
ENTRY_PLUG = """<path d="M48 10Q64 2 81 11L89 97Q84 118 65 122Q45 117 40 99Z" fill="#e3e6d9"/>
<path d="M47 27H82L84 40H45Z" fill="#d78143"/>
<path d="M45 79H86L88 94H42Z" fill="#949b9c"/>
<path d="M55 47H65V67H55ZM73 47V67" fill="none" stroke="#4b4f60" stroke-width="3"/>
<path d="M52 102L65 111L77 101" fill="none" stroke="#4b4f60" stroke-width="2"/>"""
MAGI = """<path d="M48 10H80L88 39L64 54L40 39Z" fill="#e3ded1"/>
<path d="M18 56L47 47L62 74L44 106H12Z" fill="#b3bd92"/>
<path d="M81 47L110 56L116 106H84L66 74Z" fill="#bd93a4"/>
<path d="M64 21V37M29 68H42L29 87H42M87 67H101L93 77L101 87H87" fill="none" stroke="#493b56" stroke-width="3"/>
<path d="M62 53V68M60 75L50 89M68 75L78 89" fill="none" stroke="#db8854" stroke-width="2"/>"""
LEAF = """<path d="M104 19Q42 8 21 48Q12 66 25 88Q41 113 73 106Q102 97 105 66L87 64L96 46Z" fill="#6aa255"/>
<path d="M31 112Q55 79 91 36M57 78L41 58M70 62L88 67" fill="none" stroke="#315f42" stroke-width="4"/>"""
LETTER = """<path d="M13 30L110 23L116 99L19 108Z" fill="#f0e3bb"/>
<path d="M13 30L65 67L110 23M19 108L51 71M116 99L80 65" fill="none" stroke="#7e8f6a" stroke-width="2"/>
<circle cx="66" cy="67" r="12" fill="#b66b59"/><path d="M65 73Q52 63 68 58Q78 64 65 73Z" fill="#d3ad77" stroke-width="1.2"/>"""
GUITAR = """<path d="M57 15H74V63Q95 60 98 76Q112 99 90 113Q65 126 39 111Q18 95 36 76Q40 62 57 63Z" fill="#bb8e58"/>
<path d="M61 13H70V83H61Z" fill="#6b5b42"/>
<circle cx="65" cy="85" r="12" fill="#3e4a40"/>
<path d="M52 105H78" stroke="#5b5040" stroke-width="5"/>
<path d="M63 21V106M66 21V106M69 21V106" stroke="#e9d5ad" stroke-width="1"/>
<path d="M57 20L49 20M57 29L49 29M74 20L81 20M74 29L81 29" stroke="#a3a79a" stroke-width="3"/>"""
BELLS = """<path d="M43 18L53 30H78L88 17L67 24Z" fill="#bca26b"/>
<path d="M51 31Q37 46 27 74Q17 107 64 117Q110 111 103 81Q94 49 79 31Z" fill="#ceb57a"/>
<path d="M47 34H82" stroke="#7f7051" stroke-width="5"/>
<path d="M66 52L72 68L89 69L77 81L82 98L66 88L50 98L54 81L42 70L59 68Z" fill="#8f6a47" stroke-width="1.5"/>"""
CLOCK = """<path d="M18 28L64 7L110 28V112H18Z" fill="#c9b188"/>
<circle cx="64" cy="60" r="35" fill="#f1ecd4"/><path d="M64 35V60L79 69" fill="none" stroke="#4c6658" stroke-width="4"/>
<path d="M64 30V35M64 86V91M34 60H39M89 60H94" stroke="#4c6658" stroke-width="2"/>"""
TOWN_HALL = """<path d="M14 49H115V113H14Z" fill="#bd8b62"/>
<path d="M8 49L24 28H103L120 49Z" fill="#696576"/>
<path d="M46 30L65 16L86 30V50H46Z" fill="#c9bda4"/>
<path d="M41 31L65 11L90 31" fill="none" stroke="#686574" stroke-width="6"/>
<circle cx="65" cy="33" r="10" fill="#e8e5ce"/>
<path d="M65 25V33L69 36" fill="none" stroke="#515f59" stroke-width="1.6"/>
<path d="M23 58H43V99H23ZM86 58H107V99H86Z" fill="#4b4b55"/>
<path d="M52 58H78V113H52Z" fill="#60585b"/>
<path d="M11 114H117" stroke="#d5c8a6" stroke-width="5"/>"""
MOON_STICK = """<path d="M55 56H73V116Q65 124 57 116Z" fill="#df94b4"/>
<path d="M85 12Q58 10 54 31Q50 51 75 51Q49 68 33 45Q17 19 45 7Q66 0 85 12Z" fill="#e3c277"/>
<circle cx="63" cy="57" r="8" fill="#d7698e"/>
<path d="M55 68H74M55 104H74" stroke="#e3c277" stroke-width="5"/>
<path d="M65 25L73 32L65 42L57 32Z" fill="#eef0e7" stroke="#d1b789" stroke-width="1.3"/>"""
BROOCH = """<circle cx="64" cy="65" r="45" fill="#e0bc76"/>
<circle cx="64" cy="65" r="35" fill="#d1ad68"/>
<circle cx="64" cy="65" r="22" fill="#d6759f"/>
<circle cx="64" cy="30" r="7" fill="#c76578"/><circle cx="99" cy="65" r="7" fill="#84accb"/>
<circle cx="64" cy="100" r="7" fill="#81ae8e"/><circle cx="29" cy="65" r="7" fill="#deb878"/>
<path d="M52 58Q58 49 70 51" fill="none" stroke="#f7d5e3" stroke-width="4"/>"""


def cat(color, eyes):
    return f"""<path d="M24 57L22 13L51 34Q65 28 78 34L108 13L103 59Q116 99 64 112Q12 100 24 57Z" fill="{color}"/>
<path d="M36 65Q45 55 54 65Q48 77 37 74ZM91 65Q82 55 73 65Q79 77 90 74Z" fill="{eyes}"/>
<path d="M59 43Q46 29 64 23Q75 29 69 39Q61 36 59 43Z" fill="#e5c47a" stroke-width="1.4"/>
<path d="M60 85L68 85L64 89M64 89Q57 97 51 90M64 89Q71 97 77 90" fill="none" stroke-width="1.5"/>
<path d="M19 82L39 85M19 92L39 91M89 85L111 82M89 91L111 93" stroke-width="1.4"/>"""


LUNA_PEN = """<path d="M55 34H73V112L64 121L55 111Z" fill="#d994bb"/>
<path d="M56 39H72M55 103H73" stroke="#dfc17f" stroke-width="5"/>
<circle cx="64" cy="24" r="18" fill="#d7b970"/>
<circle cx="64" cy="24" r="11" fill="#ce6e99"/>
<path d="M55 23Q62 15 70 21" fill="none" stroke="#eed5b4" stroke-width="2"/>"""
DEKU_SHIELD = """<path d="M26 19Q64 8 101 19L99 77Q86 105 64 119Q42 105 28 77Z" fill="#9b7048"/>
<path d="M36 26Q33 61 40 85M91 26Q94 63 86 88" fill="none" stroke="#6a523c" stroke-width="2"/>
<path d="M64 37Q85 31 84 53Q81 75 58 69Q38 63 48 46Q56 34 67 44Q76 52 65 57Q54 59 59 50" fill="none" stroke="#ad5144" stroke-width="8"/>
<path d="M56 72L69 93L76 87" fill="none" stroke="#ad5144" stroke-width="7"/>"""
OCARINA = """<path d="M20 69Q19 40 56 32Q70 26 80 38L101 18L112 29L92 53Q112 72 91 91Q59 118 28 94Q16 83 20 69Z" fill="#508cb5"/>
<path d="M37 56Q49 42 64 41" fill="none" stroke="#87bad0" stroke-width="4"/>
<g fill="#253b51"><circle cx="44" cy="68" r="4"/><circle cx="59" cy="61" r="4"/><circle cx="74" cy="61" r="4"/><circle cx="48" cy="84" r="4"/><circle cx="65" cy="78" r="4"/></g>
<path d="M87 37L92 42L85 44Z" fill="#dfbf66" stroke-width="1"/>"""
TRIFORCE = """<path d="M64 13L39 56H89Z M39 56L14 100H64Z M89 56L64 100H114Z" fill="#d6b75e" stroke="#816a3f" stroke-width="2"/>
<path d="M64 23L45 55M39 66L20 99M89 66L70 99" fill="none" stroke="#f1d88a" stroke-width="2"/>"""
EMERALD = """<path d="M64 11Q27 40 47 69L64 61L81 69Q101 40 64 11Z" fill="#c0a45b"/>
<path d="M27 105Q68 115 69 78L53 67L39 62Q9 68 27 105Z M101 105Q61 115 59 78L76 67L90 62Q119 68 101 105Z" fill="#c0a45b"/>
<path d="M64 22L50 45L64 61L78 45Z M26 81L31 99L52 95L57 76L41 71Z M102 81L97 99L76 95L71 76L87 71Z" fill="#4f9366"/>
<path d="M64 27L64 55M33 80L49 89M95 80L79 89" stroke="#9dc688" stroke-width="2"/>"""
NAVI = """<path d="M53 60Q7 5 18 52Q19 70 48 72Q16 105 42 111Q61 106 62 81M75 60Q121 5 110 52Q110 71 80 72Q113 105 86 111Q67 105 66 81" fill="#b6d9d5" stroke="#5f99ad" stroke-width="2"/>
<circle cx="64" cy="69" r="19" fill="#e3f4e1" stroke="#79bbce" stroke-width="3"/>"""
SWORDFISH = """<path d="M59 16L63 4L68 16L72 46L113 70L116 80L75 66L72 94H57L54 66L12 80L15 69L55 46Z" fill="#bd4e40"/>
<path d="M55 85L50 108H78L73 85Z" fill="#795854"/>
<ellipse cx="64" cy="55" rx="14" ry="17" fill="#526e78"/>
<path d="M57 45Q66 39 72 50" fill="none" stroke="#cbbd83" stroke-width="3"/>
<path d="M64 72V113" stroke="#3e414b" stroke-width="4"/>
<path d="M39 61L22 72M89 61L107 72" stroke="#dba47a" stroke-width="2"/>"""
EIN = """<path d="M28 64L16 14Q44 13 51 43M77 44Q88 12 115 15L101 69" fill="#bc8753"/>
<path d="M28 49Q63 28 100 49L105 79Q97 109 65 116Q27 110 23 81Z" fill="#bd8c5b"/>
<path d="M54 38L64 61L76 38L75 70Q97 73 100 89Q84 115 65 116Q43 113 28 91Q34 72 55 70Z" fill="#eee4c5"/>
<ellipse cx="45" cy="65" rx="3" ry="5" fill="#27323c"/><ellipse cx="84" cy="65" rx="3" ry="5" fill="#27323c"/>
<path d="M56 84Q65 79 75 84L66 94Z" fill="#27323c"/>
<path d="M65 94Q57 102 49 95M65 94Q73 102 81 95" fill="none" stroke-width="1.6"/>"""
GOGGLES = """<path d="M13 49H115V81H13Z" fill="#6a4c4a"/>
<path d="M13 55L23 48M106 48L116 55" stroke="#cf946a" stroke-width="7"/>
<circle cx="41" cy="65" r="25" fill="#b54e40"/><circle cx="88" cy="65" r="25" fill="#b54e40"/>
<circle cx="41" cy="65" r="17" fill="#627c89"/><circle cx="88" cy="65" r="17" fill="#627c89"/>
<path d="M31 59L45 51M78 59L92 51" stroke="#b8cac9" stroke-width="3"/>
<path d="M62 63H67" stroke="#3c3d45" stroke-width="5"/>"""
RECORD = """<circle cx="64" cy="65" r="49" fill="#2c3546"/>
<circle cx="64" cy="65" r="36" fill="none" stroke="#5c6a79" stroke-width="2"/>
<circle cx="64" cy="65" r="22" fill="#c69a55"/>
<circle cx="64" cy="65" r="5" fill="#dce4d1"/>
<path d="M25 43Q37 23 57 21M74 109Q96 100 104 82" fill="none" stroke="#83918e" stroke-width="2"/>"""
PARCEL = """<path d="M18 44Q32 17 73 24L111 46L103 101Q63 122 26 100Z" fill="#719374"/>
<path d="M18 44L63 76L111 46M26 100L63 76L103 101" fill="none" stroke="#405d59" stroke-width="2"/>
<path d="M63 25V109M21 66L107 67" fill="none" stroke="#c9b48b" stroke-width="3"/>
<path d="M63 65Q41 45 39 60Q43 75 63 65Q85 45 89 60Q84 75 63 65Z" fill="none" stroke="#c9b48b" stroke-width="2"/>"""
TOTORO = """<path d="M34 40L30 9Q43 7 51 32M77 32Q86 8 97 9L94 41" fill="#899695"/>
<path d="M33 35Q13 54 17 87Q20 115 64 119Q108 115 112 87Q116 54 94 35Q64 20 33 35Z" fill="#899695"/>
<ellipse cx="64" cy="82" rx="34" ry="31" fill="#e4dbbc"/>
<circle cx="45" cy="44" r="6" fill="#edf0d8"/><circle cx="84" cy="44" r="6" fill="#edf0d8"/>
<circle cx="46" cy="45" r="2" fill="#2f4147"/><circle cx="83" cy="45" r="2" fill="#2f4147"/>
<path d="M60 50L68 50L64 54Z" fill="#2f4147"/>
<path d="M45 76L50 71L55 76M59 73L64 68L69 73M73 76L78 71L83 76M40 88L45 83L50 88M54 86L59 81L64 86M68 86L73 81L78 86M82 88L87 83L92 88" fill="none" stroke="#7f8b88" stroke-width="3"/>
<path d="M34 50L10 47M34 55L9 57M94 50L118 47M94 55L119 57" stroke-width="1.5"/>"""
ACORNS = """<path d="M25 49Q20 92 45 111Q73 92 68 49Z" fill="#b88b59"/>
<ellipse cx="46" cy="49" rx="25" ry="15" fill="#78674a"/>
<path d="M44 34Q40 20 49 15" fill="none" stroke="#78674a" stroke-width="5"/>
<path d="M77 71Q68 98 86 115Q110 109 110 84Z" fill="#c89f68"/>
<ellipse cx="94" cy="75" rx="22" ry="12" fill="#7d7050"/>
<path d="M94 64L101 51" stroke="#7d7050" stroke-width="4"/>"""
SOOT = """<path d="M21 51L15 40L33 43L34 29L46 36L56 23L64 34L79 26L81 41L100 38L96 55L111 64L97 75L104 92L86 93L78 110L66 100L52 112L44 98L26 102L28 85L12 79L23 65Z" fill="#33474b"/>
<ellipse cx="49" cy="63" rx="11" ry="13" fill="#e7ecd4"/><ellipse cx="77" cy="63" rx="11" ry="13" fill="#e7ecd4"/>
<ellipse cx="51" cy="63" rx="3" ry="5" fill="#293c43"/><ellipse cx="75" cy="63" rx="3" ry="5" fill="#293c43"/>"""
CATBUS = """<path d="M15 56L15 23L32 39Q45 34 57 44L109 45Q119 60 111 93H36Q12 90 15 56Z" fill="#b2945f"/>
<path d="M28 45L29 21L44 43" fill="#b2945f"/>
<path d="M48 54H104V74H48Z" fill="#e1d59a"/>
<path d="M61 54V74M76 54V74M91 54V74" stroke="#635d47" stroke-width="3"/>
<path d="M25 91L20 110M41 91L36 113M57 91L52 113M73 91L68 113M89 91L84 113M105 89L100 110" stroke="#b2945f" stroke-width="7"/>
<ellipse cx="23" cy="60" rx="6" ry="9" fill="#e6d579"/><ellipse cx="39" cy="60" rx="6" ry="9" fill="#e6d579"/>
<path d="M18 76Q32 91 44 76L44 86Q29 99 18 86Z" fill="#f0e3bd" stroke-width="1.3"/>
<path d="M26 84V91M34 84V92M14 50L8 48M15 65L6 66" stroke-width="1.2"/>
<path d="M114 80Q127 79 119 61" fill="none" stroke="#b2945f" stroke-width="5"/>"""
LITTLE_TOTOROS = """<path d="M22 46L20 14L36 35L49 14L49 46Q69 87 43 113Q6 110 13 76Z" fill="#b3d3df"/>
<ellipse cx="35" cy="85" rx="15" ry="21" fill="#e7ead8"/>
<circle cx="29" cy="52" r="4" fill="#eef2de"/><circle cx="42" cy="52" r="4" fill="#eef2de"/>
<circle cx="30" cy="52" r="1.5" fill="#314954"/><circle cx="41" cy="52" r="1.5" fill="#314954"/>
<path d="M78 63L75 39L87 55L100 39L100 63Q118 101 96 116Q68 117 69 91Z" fill="#edf0dd"/>
<circle cx="83" cy="71" r="2" fill="#314954"/><circle cx="96" cy="71" r="2" fill="#314954"/>"""
SQUID = """<path d="M64 13Q25 39 15 70L38 66L31 105L48 91L53 116L65 94L77 116L82 91L100 105L92 66L115 70Q104 37 64 13Z" fill="#bf7acb"/>
<path d="M39 51Q65 38 89 51L87 76Q64 88 41 76Z" fill="#242f49"/>
<ellipse cx="52" cy="64" rx="8" ry="12" fill="#f3f0d4"/><ellipse cx="77" cy="64" rx="8" ry="12" fill="#f3f0d4"/>
<ellipse cx="54" cy="65" rx="3" ry="6" fill="#242f49"/><ellipse cx="75" cy="65" rx="3" ry="6" fill="#242f49"/>"""
ROLLER = """<path d="M35 52V73H67V110H80V63H47V52" fill="none" stroke="#697d89" stroke-width="8"/>
<rect x="14" y="16" width="99" height="36" rx="8" fill="#64c4c2"/>
<path d="M22 22H105M21 46H106" stroke="#a4e68c" stroke-width="4"/>
<path d="M67 90H81V116H67Z" fill="#ed8d83"/>"""
INKTANK = """<path d="M36 25Q64 10 95 25V99Q66 121 36 100Z" fill="#bddbd2"/>
<path d="M43 47H89V96Q65 110 43 96Z" fill="#a3d75e"/>
<path d="M38 25Q65 40 94 25M35 97Q65 116 95 97" fill="none" stroke="#3a4560" stroke-width="5"/>
<path d="M53 14H80V28H53Z" fill="#6e6ba5"/>
<path d="M34 49Q11 33 15 66L20 102M95 51Q115 39 113 76L107 101" fill="none" stroke="#3a4560" stroke-width="5"/>"""
JELLY = """<path d="M25 73Q12 45 36 23Q63 8 88 23Q115 42 102 73Q88 93 65 87Q42 95 25 73Z" fill="#84c7d4"/>
<path d="M55 87L51 106L37 111M75 87L80 105L94 110" fill="none" stroke="#84c7d4" stroke-width="9"/>
<path d="M57 88Q51 66 66 62Q80 65 73 89" fill="#84c7d4"/>
<ellipse cx="46" cy="52" rx="3" ry="6" fill="#333e56"/><ellipse cx="84" cy="52" rx="3" ry="6" fill="#333e56"/>"""
STRAW_HAT = """<ellipse cx="64" cy="88" rx="53" ry="22" fill="#dbbb72"/>
<path d="M29 78L36 37Q63 14 94 37L101 78Q64 99 29 78Z" fill="#dfc381"/>
<path d="M32 61Q64 80 97 61L100 77Q64 96 29 78Z" fill="#b85345"/>
<path d="M40 43Q65 27 88 43M18 89Q62 117 110 88" fill="none" stroke="#ad925a" stroke-width="2"/>"""
JOLLY_ROGER = """<path d="M17 31L110 104M17 104L110 31" stroke="#efe6d0" stroke-width="12"/>
<circle cx="64" cy="61" r="31" fill="#efe6d0"/>
<path d="M45 74H84V99H45Z" fill="#efe6d0"/>
<circle cx="51" cy="60" r="8" fill="#283d43"/><circle cx="78" cy="60" r="8" fill="#283d43"/>
<path d="M62 71L58 78H69ZM48 88H81M56 78V98M66 78V98M75 78V98" fill="none" stroke="#283d43" stroke-width="1.5"/>
<path d="M34 37Q65 20 96 37L90 18Q65 5 41 18Z" fill="#d9bc77"/>
<path d="M35 31H95V42H35Z" fill="#b55646"/>
<path d="M23 44Q65 54 106 44" stroke="#d9bc77" stroke-width="8"/>"""
LOGPOSE = """<path d="M44 9H86V119H44Z" fill="#96744f"/>
<circle cx="65" cy="65" r="40" fill="#c9a45c"/>
<circle cx="65" cy="65" r="32" fill="#b6d9df"/>
<path d="M42 47Q51 35 70 35" fill="none" stroke="#eef4de" stroke-width="4"/>
<path d="M65 87V46L73 54M65 46L57 54" fill="none" stroke="#b5544b" stroke-width="3"/>
<path d="M43 91Q65 102 88 91" fill="none" stroke="#7397aa" stroke-width="1.5"/>"""
MERRY = """<path d="M15 86H114L96 116H39Z" fill="#a47c50"/>
<path d="M63 13V94" stroke="#795e42" stroke-width="4"/>
<path d="M29 25H82L87 72Q58 79 24 72Z" fill="#efe8d1"/>
<path d="M91 34L111 77H91Z" fill="#efe8d1"/>
<path d="M27 81H109" stroke="#795e42" stroke-width="2"/>
<path d="M96 89L111 72" stroke="#a47c50" stroke-width="8"/>
<ellipse cx="110" cy="68" rx="10" ry="12" fill="#e7dfc1"/>
<path d="M104 60Q90 50 97 43Q107 40 104 52M115 60Q125 52 120 45" fill="none" stroke="#aa8b65" stroke-width="4"/>
<circle cx="113" cy="66" r="2" fill="#354441"/>
<circle cx="55" cy="51" r="11" fill="#e6dfc8"/>
<path d="M44 41H67L63 35H48Z" fill="#d9bc77"/><path d="M43 43H68" stroke="#b55646" stroke-width="3"/>
<circle cx="51" cy="50" r="2" fill="#6d6452"/><circle cx="60" cy="50" r="2" fill="#6d6452"/>
<path d="M48 57H63M52 55V61M58 55V61" stroke="#6d6452" stroke-width="1"/>"""

TOTORO_OCARINA = """<path d="M16 69Q21 43 57 40L76 48L102 28L115 39L91 62Q108 86 82 101Q50 119 26 96Q12 85 16 69Z" fill="#8b8371"/>
<path d="M30 64Q45 51 57 53" fill="none" stroke="#b4ad91" stroke-width="3"/>
<circle cx="44" cy="76" r="4" fill="#445d61"/><circle cx="59" cy="69" r="4" fill="#445d61"/>
<circle cx="73" cy="74" r="4" fill="#445d61"/><circle cx="55" cy="90" r="4" fill="#445d61"/>"""

PLAIN_DISK = """<path d="M22 15H94L110 31V114H20V18Z" fill="#82989c"/>
<path d="M37 16H87V58H37Z" fill="#e1e4cb"/><path d="M70 22H82V51H70Z" fill="#536c75"/>
<path d="M33 75H96V112H33Z" fill="#c0d1c5"/><path d="M42 87H85M42 99H76" stroke="#687e79" stroke-width="2"/>"""

FILM = """<path d="M14 22H114V108H14Z" fill="#526b76"/>
<path d="M23 40H105V90H23Z" fill="#a9c4bd"/>
<path d="M27 28H37M49 28H59M71 28H81M93 28H103M27 101H37M49 101H59M71 101H81M93 101H103" stroke="#dce1c9" stroke-width="5"/>
<path d="M30 74L53 49L75 69L92 51L102 88H26Z" fill="#698e83"/>"""

ART = {
    "midnight-calling": {
        0: ("Calling card", CALLING_CARD),
        1: ("Joker's mask", MASK),
        2: ("Metaverse Navigator phone", NAV_PHONE),
        12: ("Morgana", MORGANA),
        15: ("LeBlanc coffee", COFFEE),
    },
    "nerv-interface": {
        1: ("Unit-01 armor motif", EVA01),
        2: ("Entry Plug", ENTRY_PLUG),
        9: ("MAGI motif", MAGI),
        12: ("MAGI motif", MAGI),
    },
    "evening-post": {
        0: ("Letter", LETTER),
        1: ("Furniture leaf", LEAF),
        3: ("K.K.'s acoustic guitar", GUITAR),
        10: ("Bells bag", BELLS),
        12: ("Town Hall clock", CLOCK),
        15: ("Wild World Town Hall", TOWN_HALL),
    },
    "moonlight-letters": {
        1: ("Moon Stick", MOON_STICK),
        2: ("Transformation Brooch", BROOCH),
        9: ("Disguise Pen", LUNA_PEN),
        12: ("Luna", cat("#34374e", "#8fa8bd")),
        15: ("Artemis", cat("#f0ebdc", "#85aeb7")),
    },
    "forest-journal": {
        1: ("Deku Shield", DEKU_SHIELD),
        2: ("Navi", NAVI),
        3: ("Ocarina of Time", OCARINA),
        12: ("Triforce", TRIFORCE),
        15: ("Kokiri Emerald", EMERALD),
    },
    "bounty-terminal": {
        1: ("Swordfish II", SWORDFISH),
        2: ("Ed's goggles", GOGGLES),
        3: ("Jazz record", RECORD),
        12: ("Ein", EIN),
        15: ("Ein", EIN),
    },
    "rainy-night-stop": {
        0: ("Leaf-wrapped seed parcel", PARCEL),
        1: ("Totoro", TOTORO),
        2: ("Acorns", ACORNS),
        3: ("Totoro's ocarina", TOTORO_OCARINA),
        4: ("Film symbol", FILM),
        8: ("Save disk", PLAIN_DISK),
        10: ("Acorns", ACORNS),
        12: ("Soot sprite", SOOT),
        14: ("Small Totoros", LITTLE_TOTOROS),
        15: ("Catbus", CATBUS),
    },
    "ink-exchange": {
        1: ("Inkling squid emblem", SQUID),
        2: ("Splat Roller", ROLLER),
        9: ("Ink tank", INKTANK),
        12: ("Jellyfish", JELLY),
        15: ("Squid emblem", SQUID),
    },
    "grand-line-charts": {
        0: ("Luffy's straw hat", STRAW_HAT),
        1: ("Straw Hat Jolly Roger", JOLLY_ROGER),
        9: ("Single-needle Log Pose", LOGPOSE),
        12: ("Single-needle Log Pose", LOGPOSE),
        15: ("Going Merry", MERRY),
    },
}


def svg(theme):
    colors = {
        "midnight-calling": "#252735",
        "nerv-interface": "#413c50",
        "evening-post": "#53644d",
        "moonlight-letters": "#8a755e",
        "forest-journal": "#62583f",
        "bounty-terminal": "#253750",
        "rainy-night-stop": "#445d61",
        "ink-exchange": "#303c59",
        "grand-line-charts": "#4c4b3d",
    }
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 512 512">',
        f"<title>{theme}: named-object icon overlay</title>",
        "<desc>Original fan-art glyphs. Project-held rights are CC0; underlying franchise rights remain reserved. Transparent cells retain the base atlas artwork.</desc>",
        f'<g stroke="{colors[theme]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">',
    ]
    for index, (name, body) in ART[theme].items():
        parts.append(
            f'<g id="cell-{index}" transform="translate({index%4*128} {index//4*128})"><title>{name}</title>{body}</g>'
        )
    return "\n".join(parts + ["</g></svg>", ""])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--theme", choices=tuple(ART), action="append")
    p.add_argument("--svg-only", action="store_true")
    args = p.parse_args()
    folder = ROOT / "source/art/pop-culture"
    for theme in args.theme or ART:
        source = folder / f"{theme}-lore.svg"
        source.write_text(svg(theme))
        if not args.svg_only:
            subprocess.run(
                [
                    "convert",
                    "-background",
                    "none",
                    str(source),
                    "-strip",
                    "PNG32:" + str(folder / f"{theme}-lore.png"),
                ],
                check=True,
            )
        print(theme, "authored", len(ART[theme]), "named-object glyphs", flush=True)


if __name__ == "__main__":
    main()
