#!/usr/bin/env python3
"""Independent zero-dependency verifier for the 47 Boolean circuits in circuits/.

Checks:
  1. Strict SLP syntax (only {AND, XOR, XNOR}, 0 NOT gates, topological wire order, 0 dead gates)
  2. Exact programmatic gate/AND/XOR/XNOR/AD/GD counts matching circuits/index.json
  3. Exhaustive truth-table verification for all 4-bit (16/16) and 8-bit (256/256) S-boxes
  4. End-to-end official KAT verification executed directly through the .slp circuits:
       - ZUC-128:   3GPP TS 35.222 Test Sets 1, 2, 3
       - SNOW 3G:   3GPP TS 35.217 Test Sets 1, 2, 3
       - SOSEMANUK: eSTREAM official reference vector (Key=A7C083FEB7, IV=0011..EEFF)
       - Rabbit:    RFC 4503 Appendix A.1 (no-IV) & A.2 (with-IV)
       - RC6-32/20: Rivest et al. AES-submission KATs (128-bit & 256-bit keys)
       - CAST-256:  RFC 2612 Appendix A KEYSIZE=128 (all 12 quad-rounds + final CT)
  5. >= 256 random vector checks on every multi-word primitive and cipher circuit
  6. Exact verification of intrinsic algebraic identities (ZUC S0 3-round Feistel,
     SNOW 3G SQ = D_7(D_7(x)) ^ 0x25 over GF(2^8)/0x169, CAST-256 S1..S4 ANF degree 4)
  7. Fail-closed last-gate mutation control on every single .slp circuit
"""
import json
import pathlib
import random
import re
import struct
import sys
import time

M32 = 0xFFFFFFFF
M31 = 0x7FFFFFFF

ZUC_S0 = [
    0x3e,0x72,0x5b,0x47,0xca,0xe0,0x00,0x33,0x04,0xd1,0x54,0x98,0x09,0xb9,0x6d,0xcb,
    0x7b,0x1b,0xf9,0x32,0xaf,0x9d,0x6a,0xa5,0xb8,0x2d,0xfc,0x1d,0x08,0x53,0x03,0x90,
    0x4d,0x4e,0x84,0x99,0xe4,0xce,0xd9,0x91,0xdd,0xb6,0x85,0x48,0x8b,0x29,0x6e,0xac,
    0xcd,0xc1,0xf8,0x1e,0x73,0x43,0x69,0xc6,0xb5,0xbd,0xfd,0x39,0x63,0x20,0xd4,0x38,
    0x76,0x7d,0xb2,0xa7,0xcf,0xed,0x57,0xc5,0xf3,0x2c,0xbb,0x14,0x21,0x06,0x55,0x9b,
    0xe3,0xef,0x5e,0x31,0x4f,0x7f,0x5a,0xa4,0x0d,0x82,0x51,0x49,0x5f,0xba,0x58,0x1c,
    0x4a,0x16,0xd5,0x17,0xa8,0x92,0x24,0x1f,0x8c,0xff,0xd8,0xae,0x2e,0x01,0xd3,0xad,
    0x3b,0x4b,0xda,0x46,0xeb,0xc9,0xde,0x9a,0x8f,0x87,0xd7,0x3a,0x80,0x6f,0x2f,0xc8,
    0xb1,0xb4,0x37,0xf7,0x0a,0x22,0x13,0x28,0x7c,0xcc,0x3c,0x89,0xc7,0xc3,0x96,0x56,
    0x07,0xbf,0x7e,0xf0,0x0b,0x2b,0x97,0x52,0x35,0x41,0x79,0x61,0xa6,0x4c,0x10,0xfe,
    0xbc,0x26,0x95,0x88,0x8a,0xb0,0xa3,0xfb,0xc0,0x18,0x94,0xf2,0xe1,0xe5,0xe9,0x5d,
    0xd0,0xdc,0x11,0x66,0x64,0x5c,0xec,0x59,0x42,0x75,0x12,0xf5,0x74,0x9c,0xaa,0x23,
    0x0e,0x86,0xab,0xbe,0x2a,0x02,0xe7,0x67,0xe6,0x44,0xa2,0x6c,0xc2,0x93,0x9f,0xf1,
    0xf6,0xfa,0x36,0xd2,0x50,0x68,0x9e,0x62,0x71,0x15,0x3d,0xd6,0x40,0xc4,0xe2,0x0f,
    0x8e,0x83,0x77,0x6b,0x25,0x05,0x3f,0x0c,0x30,0xea,0x70,0xb7,0xa1,0xe8,0xa9,0x65,
    0x8d,0x27,0x1a,0xdb,0x81,0xb3,0xa0,0xf4,0x45,0x7a,0x19,0xdf,0xee,0x78,0x34,0x60,
]
ZUC_S1 = [
    0x55,0xc2,0x63,0x71,0x3b,0xc8,0x47,0x86,0x9f,0x3c,0xda,0x5b,0x29,0xaa,0xfd,0x77,
    0x8c,0xc5,0x94,0x0c,0xa6,0x1a,0x13,0x00,0xe3,0xa8,0x16,0x72,0x40,0xf9,0xf8,0x42,
    0x44,0x26,0x68,0x96,0x81,0xd9,0x45,0x3e,0x10,0x76,0xc6,0xa7,0x8b,0x39,0x43,0xe1,
    0x3a,0xb5,0x56,0x2a,0xc0,0x6d,0xb3,0x05,0x22,0x66,0xbf,0xdc,0x0b,0xfa,0x62,0x48,
    0xdd,0x20,0x11,0x06,0x36,0xc9,0xc1,0xcf,0xf6,0x27,0x52,0xbb,0x69,0xf5,0xd4,0x87,
    0x7f,0x84,0x4c,0xd2,0x9c,0x57,0xa4,0xbc,0x4f,0x9a,0xdf,0xfe,0xd6,0x8d,0x7a,0xeb,
    0x2b,0x53,0xd8,0x5c,0xa1,0x14,0x17,0xfb,0x23,0xd5,0x7d,0x30,0x67,0x73,0x08,0x09,
    0xee,0xb7,0x70,0x3f,0x61,0xb2,0x19,0x8e,0x4e,0xe5,0x4b,0x93,0x8f,0x5d,0xdb,0xa9,
    0xad,0xf1,0xae,0x2e,0xcb,0x0d,0xfc,0xf4,0x2d,0x46,0x6e,0x1d,0x97,0xe8,0xd1,0xe9,
    0x4d,0x37,0xa5,0x75,0x5e,0x83,0x9e,0xab,0x82,0x9d,0xb9,0x1c,0xe0,0xcd,0x49,0x89,
    0x01,0xb6,0xbd,0x58,0x24,0xa2,0x5f,0x38,0x78,0x99,0x15,0x90,0x50,0xb8,0x95,0xe4,
    0xd0,0x91,0xc7,0xce,0xed,0x0f,0xb4,0x6f,0xa0,0xcc,0xf0,0x02,0x4a,0x79,0xc3,0xde,
    0xa3,0xef,0xea,0x51,0xe6,0x6b,0x18,0xec,0x1b,0x2c,0x80,0xf7,0x74,0xe7,0xff,0x21,
    0x5a,0x6a,0x54,0x1e,0x41,0x31,0x92,0x35,0xc4,0x33,0x07,0x0a,0xba,0x7e,0x0e,0x34,
    0x88,0xb1,0x98,0x7c,0xf3,0x3d,0x60,0x6c,0x7b,0xca,0xd3,0x1f,0x32,0x65,0x04,0x28,
    0x64,0xbe,0x85,0x9b,0x2f,0x59,0x8a,0xd7,0xb0,0x25,0xac,0xaf,0x12,0x03,0xe2,0xf2,
]
ZUC_EK_D = [0x44D7, 0x26BC, 0x626B, 0x135E, 0x5789, 0x35E2, 0x7135, 0x09AF,
            0x4D78, 0x2F13, 0x6BC4, 0x1AF1, 0x5E26, 0x3C4D, 0x789A, 0x47AC]

SNOW_SR = [
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
]
SNOW_SQ = [
    0x25,0x24,0x73,0x67,0xd7,0xae,0x5c,0x30,0xa4,0xee,0x6e,0xcb,0x7d,0xb5,0x82,0xdb,
    0xe4,0x8e,0x48,0x49,0x4f,0x5d,0x6a,0x78,0x70,0x88,0xe8,0x5f,0x5e,0x84,0x65,0xe2,
    0xd8,0xe9,0xcc,0xed,0x40,0x2f,0x11,0x28,0x57,0xd2,0xac,0xe3,0x4a,0x15,0x1b,0xb9,
    0xb2,0x80,0x85,0xa6,0x2e,0x02,0x47,0x29,0x07,0x4b,0x0e,0xc1,0x51,0xaa,0x89,0xd4,
    0xca,0x01,0x46,0xb3,0xef,0xdd,0x44,0x7b,0xc2,0x7f,0xbe,0xc3,0x9f,0x20,0x4c,0x64,
    0x83,0xa2,0x68,0x42,0x13,0xb4,0x41,0xcd,0xba,0xc6,0xbb,0x6d,0x4d,0x71,0x21,0xf4,
    0x8d,0xb0,0xe5,0x93,0xfe,0x8f,0xe6,0xcf,0x43,0x45,0x31,0x22,0x37,0x36,0x96,0xfa,
    0xbc,0x0f,0x08,0x52,0x1d,0x55,0x1a,0xc5,0x4e,0x23,0x69,0x7a,0x92,0xff,0x5b,0x5a,
    0xeb,0x9a,0x1c,0xa9,0xd1,0x7e,0x0d,0xfc,0x50,0x8a,0xb6,0x62,0xf5,0x0a,0xf8,0xdc,
    0x03,0x3c,0x0c,0x39,0xf1,0xb8,0xf3,0x3d,0xf2,0xd5,0x97,0x66,0x81,0x32,0xa0,0x00,
    0x06,0xce,0xf6,0xea,0xb7,0x17,0xf7,0x8c,0x79,0xd6,0xa7,0xbf,0x8b,0x3f,0x1f,0x53,
    0x63,0x75,0x35,0x2c,0x60,0xfd,0x27,0xd3,0x94,0xa5,0x7c,0xa1,0x05,0x58,0x2d,0xbd,
    0xd9,0xc7,0xaf,0x6b,0x54,0x0b,0xe0,0x38,0x04,0xc8,0x9d,0xe7,0x14,0xb1,0x87,0x9c,
    0xdf,0x6f,0xf9,0xda,0x2a,0xc4,0x59,0x16,0x74,0x91,0xab,0x26,0x61,0x76,0x34,0x2b,
    0xad,0x99,0xfb,0x72,0xec,0x33,0x12,0xde,0x98,0x3b,0xc0,0x9b,0x3e,0x18,0x10,0x3a,
    0x56,0xe1,0x77,0xc9,0x1e,0x9e,0x95,0xa3,0x90,0x19,0xa8,0x6c,0x09,0xd0,0xf0,0x86,
]

SERPENT_SBOXES = [[3, 8, 15, 1, 10, 6, 5, 11, 14, 13, 4, 2, 7, 0, 9, 12], [15, 12, 2, 7, 9, 0, 5, 10, 1, 11, 14, 8, 6, 13, 3, 4], [8, 6, 7, 9, 3, 12, 10, 15, 13, 1, 14, 4, 0, 11, 5, 2], [0, 15, 11, 8, 12, 9, 6, 3, 13, 1, 2, 4, 10, 7, 5, 14], [1, 15, 8, 3, 12, 0, 11, 6, 2, 5, 4, 10, 9, 14, 7, 13], [15, 5, 2, 11, 4, 10, 9, 12, 0, 3, 14, 8, 13, 6, 7, 1], [7, 2, 12, 5, 8, 4, 6, 11, 14, 9, 1, 15, 13, 3, 10, 0], [1, 13, 15, 0, 14, 8, 2, 11, 7, 4, 12, 10, 9, 3, 5, 6]]
SOSE_MULA_BASIS = ['0xe19fcf13', '0x6b973726', '0xd6876e4c', '0x5a7dc98', '0xae71199', '0x1467229b', '0x28ce449f', '0x50358897']
SOSE_DIVA_BASIS = ['0x180f40cd', '0x301e8033', '0x603ca966', '0xc078fbcc', '0x29f05f31', '0x5249be62', '0xa492d5c4', '0xe18d0321']
SOSE_MULA_BASIS = [int(x, 16) for x in SOSE_MULA_BASIS]
SOSE_DIVA_BASIS = [int(x, 16) for x in SOSE_DIVA_BASIS]

RABBIT_A = [0x4D34D34D, 0xD34D34D3, 0x34D34D34, 0x4D34D34D,
            0xD34D34D3, 0x34D34D34, 0x4D34D34D, 0xD34D34D3]

CAST_S1 = [
    0x30fb40d4,0x9fa0ff0b,0x6beccd2f,0x3f258c7a,0x1e213f2f,0x9c004dd3,0x6003e540,0xcf9fc949,
    0xbfd4af27,0x88bbbdb5,0xe2034090,0x98d09675,0x6e63a0e0,0x15c361d2,0xc2e7661d,0x22d4ff8e,
    0x28683b6f,0xc07fd059,0xff2379c8,0x775f50e2,0x43c340d3,0xdf2f8656,0x887ca41a,0xa2d2bd2d,
    0xa1c9e0d6,0x346c4819,0x61b76d87,0x22540f2f,0x2abe32e1,0xaa54166b,0x22568e3a,0xa2d341d0,
    0x66db40c8,0xa784392f,0x004dff2f,0x2db9d2de,0x97943fac,0x4a97c1d8,0x527644b7,0xb5f437a7,
    0xb82cbaef,0xd751d159,0x6ff7f0ed,0x5a097a1f,0x827b68d0,0x90ecf52e,0x22b0c054,0xbc8e5935,
    0x4b6d2f7f,0x50bb64a2,0xd2664910,0xbee5812d,0xb7332290,0xe93b159f,0xb48ee411,0x4bff345d,
    0xfd45c240,0xad31973f,0xc4f6d02e,0x55fc8165,0xd5b1caad,0xa1ac2dae,0xa2d4b76d,0xc19b0c50,
    0x882240f2,0x0c6e4f38,0xa4e4bfd7,0x4f5ba272,0x564c1d2f,0xc59c5319,0xb949e354,0xb04669fe,
    0xb1b6ab8a,0xc71358dd,0x6385c545,0x110f935d,0x57538ad5,0x6a390493,0xe63d37e0,0x2a54f6b3,
    0x3a787d5f,0x6276a0b5,0x19a6fcdf,0x7a42206a,0x29f9d4d5,0xf61b1891,0xbb72275e,0xaa508167,
    0x38901091,0xc6b505eb,0x84c7cb8c,0x2ad75a0f,0x874a1427,0xa2d1936b,0x2ad286af,0xaa56d291,
    0xd7894360,0x425c750d,0x93b39e26,0x187184c9,0x6c00b32d,0x73e2bb14,0xa0bebc3c,0x54623779,
    0x64459eab,0x3f328b82,0x7718cf82,0x59a2cea6,0x04ee002e,0x89fe78e6,0x3fab0950,0x325ff6c2,
    0x81383f05,0x6963c5c8,0x76cb5ad6,0xd49974c9,0xca180dcf,0x380782d5,0xc7fa5cf6,0x8ac31511,
    0x35e79e13,0x47da91d0,0xf40f9086,0xa7e2419e,0x31366241,0x051ef495,0xaa573b04,0x4a805d8d,
    0x548300d0,0x00322a3c,0xbf64cddf,0xba57a68e,0x75c6372b,0x50afd341,0xa7c13275,0x915a0bf5,
    0x6b54bfab,0x2b0b1426,0xab4cc9d7,0x449ccd82,0xf7fbf265,0xab85c5f3,0x1b55db94,0xaad4e324,
    0xcfa4bd3f,0x2deaa3e2,0x9e204d02,0xc8bd25ac,0xeadf55b3,0xd5bd9e98,0xe31231b2,0x2ad5ad6c,
    0x954329de,0xadbe4528,0xd8710f69,0xaa51c90f,0xaa786bf6,0x22513f1e,0xaa51a79b,0x2ad344cc,
    0x7b5a41f0,0xd37cfbad,0x1b069505,0x41ece491,0xb4c332e6,0x032268d4,0xc9600acc,0xce387e6d,
    0xbf6bb16c,0x6a70fb78,0x0d03d9c9,0xd4df39de,0xe01063da,0x4736f464,0x5ad328d8,0xb347cc96,
    0x75bb0fc3,0x98511bfb,0x4ffbcc35,0xb58bcf6a,0xe11f0abc,0xbfc5fe4a,0xa70aec10,0xac39570a,
    0x3f04442f,0x6188b153,0xe0397a2e,0x5727cb79,0x9ceb418f,0x1cacd68d,0x2ad37c96,0x0175cb9d,
    0xc69dff09,0xc75b65f0,0xd9db40d8,0xec0e7779,0x4744ead4,0xb11c3274,0xdd24cb9e,0x7e1c54bd,
    0xf01144f9,0xd2240eb1,0x9675b3fd,0xa3ac3755,0xd47c27af,0x51c85f4d,0x56907596,0xa5bb15e6,
    0x580304f0,0xca042cf1,0x011a37ea,0x8dbfaadb,0x35ba3e4a,0x3526ffa0,0xc37b4d09,0xbc306ed9,
    0x98a52666,0x5648f725,0xff5e569d,0x0ced63d0,0x7c63b2cf,0x700b45e1,0xd5ea50f1,0x85a92872,
    0xaf1fbda7,0xd4234870,0xa7870bf3,0x2d3b4d79,0x42e04198,0x0cd0ede7,0x26470db8,0xf881814c,
    0x474d6ad7,0x7c0c5e5c,0xd1231959,0x381b7298,0xf5d2f4db,0xab838653,0x6e2f1e23,0x83719c9e,
    0xbd91e046,0x9a56456e,0xdc39200c,0x20c8c571,0x962bda1c,0xe1e696ff,0xb141ab08,0x7cca89b9,
    0x1a69e783,0x02cc4843,0xa2f7c579,0x429ef47d,0x427b169c,0x5ac9f049,0xdd8f0f00,0x5c8165bf,
]
CAST_S2 = [
    0x1f201094,0xef0ba75b,0x69e3cf7e,0x393f4380,0xfe61cf7a,0xeec5207a,0x55889c94,0x72fc0651,
    0xada7ef79,0x4e1d7235,0xd55a63ce,0xde0436ba,0x99c430ef,0x5f0c0794,0x18dcdb7d,0xa1d6eff3,
    0xa0b52f7b,0x59e83605,0xee15b094,0xe9ffd909,0xdc440086,0xef944459,0xba83ccb3,0xe0c3cdfb,
    0xd1da4181,0x3b092ab1,0xf997f1c1,0xa5e6cf7b,0x01420ddb,0xe4e7ef5b,0x25a1ff41,0xe180f806,
    0x1fc41080,0x179bee7a,0xd37ac6a9,0xfe5830a4,0x98de8b7f,0x77e83f4e,0x79929269,0x24fa9f7b,
    0xe113c85b,0xacc40083,0xd7503525,0xf7ea615f,0x62143154,0x0d554b63,0x5d681121,0xc866c359,
    0x3d63cf73,0xcee234c0,0xd4d87e87,0x5c672b21,0x071f6181,0x39f7627f,0x361e3084,0xe4eb573b,
    0x602f64a4,0xd63acd9c,0x1bbc4635,0x9e81032d,0x2701f50c,0x99847ab4,0xa0e3df79,0xba6cf38c,
    0x10843094,0x2537a95e,0xf46f6ffe,0xa1ff3b1f,0x208cfb6a,0x8f458c74,0xd9e0a227,0x4ec73a34,
    0xfc884f69,0x3e4de8df,0xef0e0088,0x3559648d,0x8a45388c,0x1d804366,0x721d9bfd,0xa58684bb,
    0xe8256333,0x844e8212,0x128d8098,0xfed33fb4,0xce280ae1,0x27e19ba5,0xd5a6c252,0xe49754bd,
    0xc5d655dd,0xeb667064,0x77840b4d,0xa1b6a801,0x84db26a9,0xe0b56714,0x21f043b7,0xe5d05860,
    0x54f03084,0x066ff472,0xa31aa153,0xdadc4755,0xb5625dbf,0x68561be6,0x83ca6b94,0x2d6ed23b,
    0xeccf01db,0xa6d3d0ba,0xb6803d5c,0xaf77a709,0x33b4a34c,0x397bc8d6,0x5ee22b95,0x5f0e5304,
    0x81ed6f61,0x20e74364,0xb45e1378,0xde18639b,0x881ca122,0xb96726d1,0x8049a7e8,0x22b7da7b,
    0x5e552d25,0x5272d237,0x79d2951c,0xc60d894c,0x488cb402,0x1ba4fe5b,0xa4b09f6b,0x1ca815cf,
    0xa20c3005,0x8871df63,0xb9de2fcb,0x0cc6c9e9,0x0beeff53,0xe3214517,0xb4542835,0x9f63293c,
    0xee41e729,0x6e1d2d7c,0x50045286,0x1e6685f3,0xf33401c6,0x30a22c95,0x31a70850,0x60930f13,
    0x73f98417,0xa1269859,0xec645c44,0x52c877a9,0xcdff33a6,0xa02b1741,0x7cbad9a2,0x2180036f,
    0x50d99c08,0xcb3f4861,0xc26bd765,0x64a3f6ab,0x80342676,0x25a75e7b,0xe4e6d1fc,0x20c710e6,
    0xcdf0b680,0x17844d3b,0x31eef84d,0x7e0824e4,0x2ccb49eb,0x846a3bae,0x8ff77888,0xee5d60f6,
    0x7af75673,0x2fdd5cdb,0xa11631c1,0x30f66f43,0xb3faec54,0x157fd7fa,0xef8579cc,0xd152de58,
    0xdb2ffd5e,0x8f32ce19,0x306af97a,0x02f03ef8,0x99319ad5,0xc242fa0f,0xa7e3ebb0,0xc68e4906,
    0xb8da230c,0x80823028,0xdcdef3c8,0xd35fb171,0x088a1bc8,0xbec0c560,0x61a3c9e8,0xbca8f54d,
    0xc72feffa,0x22822e99,0x82c570b4,0xd8d94e89,0x8b1c34bc,0x301e16e6,0x273be979,0xb0ffeaa6,
    0x61d9b8c6,0x00b24869,0xb7ffce3f,0x08dc283b,0x43daf65a,0xf7e19798,0x7619b72f,0x8f1c9ba4,
    0xdc8637a0,0x16a7d3b1,0x9fc393b7,0xa7136eeb,0xc6bcc63e,0x1a513742,0xef6828bc,0x520365d6,
    0x2d6a77ab,0x3527ed4b,0x821fd216,0x095c6e2e,0xdb92f2fb,0x5eea29cb,0x145892f5,0x91584f7f,
    0x5483697b,0x2667a8cc,0x85196048,0x8c4bacea,0x833860d4,0x0d23e0f9,0x6c387e8a,0x0ae6d249,
    0xb284600c,0xd835731d,0xdcb1c647,0xac4c56ea,0x3ebd81b3,0x230eabb0,0x6438bc87,0xf0b5b1fa,
    0x8f5ea2b3,0xfc184642,0x0a036b7a,0x4fb089bd,0x649da589,0xa345415e,0x5c038323,0x3e5d3bb9,
    0x43d79572,0x7e6dd07c,0x06dfdf1e,0x6c6cc4ef,0x7160a539,0x73bfbe70,0x83877605,0x4523ecf1,
]
CAST_S3 = [
    0x8defc240,0x25fa5d9f,0xeb903dbf,0xe810c907,0x47607fff,0x369fe44b,0x8c1fc644,0xaececa90,
    0xbeb1f9bf,0xeefbcaea,0xe8cf1950,0x51df07ae,0x920e8806,0xf0ad0548,0xe13c8d83,0x927010d5,
    0x11107d9f,0x07647db9,0xb2e3e4d4,0x3d4f285e,0xb9afa820,0xfade82e0,0xa067268b,0x8272792e,
    0x553fb2c0,0x489ae22b,0xd4ef9794,0x125e3fbc,0x21fffcee,0x825b1bfd,0x9255c5ed,0x1257a240,
    0x4e1a8302,0xbae07fff,0x528246e7,0x8e57140e,0x3373f7bf,0x8c9f8188,0xa6fc4ee8,0xc982b5a5,
    0xa8c01db7,0x579fc264,0x67094f31,0xf2bd3f5f,0x40fff7c1,0x1fb78dfc,0x8e6bd2c1,0x437be59b,
    0x99b03dbf,0xb5dbc64b,0x638dc0e6,0x55819d99,0xa197c81c,0x4a012d6e,0xc5884a28,0xccc36f71,
    0xb843c213,0x6c0743f1,0x8309893c,0x0feddd5f,0x2f7fe850,0xd7c07f7e,0x02507fbf,0x5afb9a04,
    0xa747d2d0,0x1651192e,0xaf70bf3e,0x58c31380,0x5f98302e,0x727cc3c4,0x0a0fb402,0x0f7fef82,
    0x8c96fdad,0x5d2c2aae,0x8ee99a49,0x50da88b8,0x8427f4a0,0x1eac5790,0x796fb449,0x8252dc15,
    0xefbd7d9b,0xa672597d,0xada840d8,0x45f54504,0xfa5d7403,0xe83ec305,0x4f91751a,0x925669c2,
    0x23efe941,0xa903f12e,0x60270df2,0x0276e4b6,0x94fd6574,0x927985b2,0x8276dbcb,0x02778176,
    0xf8af918d,0x4e48f79e,0x8f616ddf,0xe29d840e,0x842f7d83,0x340ce5c8,0x96bbb682,0x93b4b148,
    0xef303cab,0x984faf28,0x779faf9b,0x92dc560d,0x224d1e20,0x8437aa88,0x7d29dc96,0x2756d3dc,
    0x8b907cee,0xb51fd240,0xe7c07ce3,0xe566b4a1,0xc3e9615e,0x3cf8209d,0x6094d1e3,0xcd9ca341,
    0x5c76460e,0x00ea983b,0xd4d67881,0xfd47572c,0xf76cedd9,0xbda8229c,0x127dadaa,0x438a074e,
    0x1f97c090,0x081bdb8a,0x93a07ebe,0xb938ca15,0x97b03cff,0x3dc2c0f8,0x8d1ab2ec,0x64380e51,
    0x68cc7bfb,0xd90f2788,0x12490181,0x5de5ffd4,0xdd7ef86a,0x76a2e214,0xb9a40368,0x925d958f,
    0x4b39fffa,0xba39aee9,0xa4ffd30b,0xfaf7933b,0x6d498623,0x193cbcfa,0x27627545,0x825cf47a,
    0x61bd8ba0,0xd11e42d1,0xcead04f4,0x127ea392,0x10428db7,0x8272a972,0x9270c4a8,0x127de50b,
    0x285ba1c8,0x3c62f44f,0x35c0eaa5,0xe805d231,0x428929fb,0xb4fcdf82,0x4fb66a53,0x0e7dc15b,
    0x1f081fab,0x108618ae,0xfcfd086d,0xf9ff2889,0x694bcc11,0x236a5cae,0x12deca4d,0x2c3f8cc5,
    0xd2d02dfe,0xf8ef5896,0xe4cf52da,0x95155b67,0x494a488c,0xb9b6a80c,0x5c8f82bc,0x89d36b45,
    0x3a609437,0xec00c9a9,0x44715253,0x0a874b49,0xd773bc40,0x7c34671c,0x02717ef6,0x4feb5536,
    0xa2d02fff,0xd2bf60c4,0xd43f03c0,0x50b4ef6d,0x07478cd1,0x006e1888,0xa2e53f55,0xb9e6d4bc,
    0xa2048016,0x97573833,0xd7207d67,0xde0f8f3d,0x72f87b33,0xabcc4f33,0x7688c55d,0x7b00a6b0,
    0x947b0001,0x570075d2,0xf9bb88f8,0x8942019e,0x4264a5ff,0x856302e0,0x72dbd92b,0xee971b69,
    0x6ea22fde,0x5f08ae2b,0xaf7a616d,0xe5c98767,0xcf1febd2,0x61efc8c2,0xf1ac2571,0xcc8239c2,
    0x67214cb8,0xb1e583d1,0xb7dc3e62,0x7f10bdce,0xf90a5c38,0x0ff0443d,0x606e6dc6,0x60543a49,
    0x5727c148,0x2be98a1d,0x8ab41738,0x20e1be24,0xaf96da0f,0x68458425,0x99833be5,0x600d457d,
    0x282f9350,0x8334b362,0xd91d1120,0x2b6d8da0,0x642b1e31,0x9c305a00,0x52bce688,0x1b03588a,
    0xf7baefd5,0x4142ed9c,0xa4315c11,0x83323ec5,0xdfef4636,0xa133c501,0xe9d3531c,0xee353783,
]
CAST_S4 = [
    0x9db30420,0x1fb6e9de,0xa7be7bef,0xd273a298,0x4a4f7bdb,0x64ad8c57,0x85510443,0xfa020ed1,
    0x7e287aff,0xe60fb663,0x095f35a1,0x79ebf120,0xfd059d43,0x6497b7b1,0xf3641f63,0x241e4adf,
    0x28147f5f,0x4fa2b8cd,0xc9430040,0x0cc32220,0xfdd30b30,0xc0a5374f,0x1d2d00d9,0x24147b15,
    0xee4d111a,0x0fca5167,0x71ff904c,0x2d195ffe,0x1a05645f,0x0c13fefe,0x081b08ca,0x05170121,
    0x80530100,0xe83e5efe,0xac9af4f8,0x7fe72701,0xd2b8ee5f,0x06df4261,0xbb9e9b8a,0x7293ea25,
    0xce84ffdf,0xf5718801,0x3dd64b04,0xa26f263b,0x7ed48400,0x547eebe6,0x446d4ca0,0x6cf3d6f5,
    0x2649abdf,0xaea0c7f5,0x36338cc1,0x503f7e93,0xd3772061,0x11b638e1,0x72500e03,0xf80eb2bb,
    0xabe0502e,0xec8d77de,0x57971e81,0xe14f6746,0xc9335400,0x6920318f,0x081dbb99,0xffc304a5,
    0x4d351805,0x7f3d5ce3,0xa6c866c6,0x5d5bcca9,0xdaec6fea,0x9f926f91,0x9f46222f,0x3991467d,
    0xa5bf6d8e,0x1143c44f,0x43958302,0xd0214eeb,0x022083b8,0x3fb6180c,0x18f8931e,0x281658e6,
    0x26486e3e,0x8bd78a70,0x7477e4c1,0xb506e07c,0xf32d0a25,0x79098b02,0xe4eabb81,0x28123b23,
    0x69dead38,0x1574ca16,0xdf871b62,0x211c40b7,0xa51a9ef9,0x0014377b,0x041e8ac8,0x09114003,
    0xbd59e4d2,0xe3d156d5,0x4fe876d5,0x2f91a340,0x557be8de,0x00eae4a7,0x0ce5c2ec,0x4db4bba6,
    0xe756bdff,0xdd3369ac,0xec17b035,0x06572327,0x99afc8b0,0x56c8c391,0x6b65811c,0x5e146119,
    0x6e85cb75,0xbe07c002,0xc2325577,0x893ff4ec,0x5bbfc92d,0xd0ec3b25,0xb7801ab7,0x8d6d3b24,
    0x20c763ef,0xc366a5fc,0x9c382880,0x0ace3205,0xaac9548a,0xeca1d7c7,0x041afa32,0x1d16625a,
    0x6701902c,0x9b757a54,0x31d477f7,0x9126b031,0x36cc6fdb,0xc70b8b46,0xd9e66a48,0x56e55a79,
    0x026a4ceb,0x52437eff,0x2f8f76b4,0x0df980a5,0x8674cde3,0xedda04eb,0x17a9be04,0x2c18f4df,
    0xb7747f9d,0xab2af7b4,0xefc34d20,0x2e096b7c,0x1741a254,0xe5b6a035,0x213d42f6,0x2c1c7c26,
    0x61c2f50f,0x6552daf9,0xd2c231f8,0x25130f69,0xd8167fa2,0x0418f2c8,0x001a96a6,0x0d1526ab,
    0x63315c21,0x5e0a72ec,0x49bafefd,0x187908d9,0x8d0dbd86,0x311170a7,0x3e9b640c,0xcc3e10d7,
    0xd5cad3b6,0x0caec388,0xf73001e1,0x6c728aff,0x71eae2a1,0x1f9af36e,0xcfcbd12f,0xc1de8417,
    0xac07be6b,0xcb44a1d8,0x8b9b0f56,0x013988c3,0xb1c52fca,0xb4be31cd,0xd8782806,0x12a3a4e2,
    0x6f7de532,0x58fd7eb6,0xd01ee900,0x24adffc2,0xf4990fc5,0x9711aac5,0x001d7b95,0x82e5e7d2,
    0x109873f6,0x00613096,0xc32d9521,0xada121ff,0x29908415,0x7fbb977f,0xaf9eb3db,0x29c9ed2a,
    0x5ce2a465,0xa730f32c,0xd0aa3fe8,0x8a5cc091,0xd49e2ce7,0x0ce454a9,0xd60acd86,0x015f1919,
    0x77079103,0xdea03af6,0x78a8565e,0xdee356df,0x21f05cbe,0x8b75e387,0xb3c50651,0xb8a5c3ef,
    0xd8eeb6d2,0xe523be77,0xc2154529,0x2f69efdf,0xafe67afb,0xf470c4b2,0xf3e0eb5b,0xd6cc9876,
    0x39e4460c,0x1fda8538,0x1987832f,0xca007367,0xa99144f8,0x296b299e,0x492fc295,0x9266beab,
    0xb5676e69,0x9bd3ddda,0xdf7e052f,0xdb25701c,0x1b5e51ee,0xf65324e6,0x6afce36c,0x0316cc04,
    0x8644213e,0xb7dc59d0,0x7965291f,0xccd6fd43,0x41823979,0x932bcdf6,0xb657c34d,0x4edfd282,
    0x7ae5290c,0x3cb9536b,0x851e20fe,0x9833557e,0x13ecf0b0,0xd3ffb372,0x3f85c5c1,0x0aef7ed2,
]


def rol32(x, k):
    k &= 31
    return ((x << k) | (x >> (32 - k))) & M32


# ==================== Reference Cipher Primitives ====================

def zuc_addm(a, b):
    c = a + b
    return (c & M31) + (c >> 31)

def zuc_mul_pow2(x, k):
    return (((x << k) | (x >> (31 - k))) & M31)

def zuc_l1(x):
    return x ^ rol32(x, 2) ^ rol32(x, 10) ^ rol32(x, 18) ^ rol32(x, 24)

def zuc_l2(x):
    return x ^ rol32(x, 8) ^ rol32(x, 14) ^ rol32(x, 22) ^ rol32(x, 30)

def zuc_s_layer(u):
    return ((ZUC_S0[(u >> 24) & 0xFF] << 24) |
            (ZUC_S1[(u >> 16) & 0xFF] << 16) |
            (ZUC_S0[(u >> 8) & 0xFF] << 8) |
            (ZUC_S1[u & 0xFF]))

def zuc_f(x0, x1, x2, r1, r2):
    w = ((x0 ^ r1) + r2) & M32
    w1 = (r1 + x1) & M32
    w2 = r2 ^ x2
    u = zuc_l1(((w1 << 16) | (w2 >> 16)) & M32)
    v = zuc_l2(((w2 << 16) | (w1 >> 16)) & M32)
    return w, zuc_s_layer(u), zuc_s_layer(v)

def zuc_bit_reorg(s):
    return (((s[15] & 0x7FFF8000) << 1) | (s[14] & 0xFFFF),
            ((s[11] & 0xFFFF) << 16) | (s[9] >> 15),
            ((s[7] & 0xFFFF) << 16) | (s[5] >> 15),
            ((s[2] & 0xFFFF) << 16) | (s[0] >> 15))

def zuc_lfsr_work_feedback(s0, s4, s10, s13, s15):
    f = s0
    f = zuc_addm(f, zuc_mul_pow2(s0, 8))
    f = zuc_addm(f, zuc_mul_pow2(s4, 20))
    f = zuc_addm(f, zuc_mul_pow2(s10, 21))
    f = zuc_addm(f, zuc_mul_pow2(s13, 17))
    f = zuc_addm(f, zuc_mul_pow2(s15, 15))
    return f

def zuc_init(key, iv):
    s = [((key[i] << 23) | (ZUC_EK_D[i] << 8) | iv[i]) for i in range(16)]
    r1 = r2 = 0
    for _ in range(32):
        x0, x1, x2, _ = zuc_bit_reorg(s)
        w, r1, r2 = zuc_f(x0, x1, x2, r1, r2)
        f = zuc_addm(zuc_lfsr_work_feedback(s[0], s[4], s[10], s[13], s[15]), w >> 1)
        s = s[1:] + [f]
    x0, x1, x2, _ = zuc_bit_reorg(s)
    _, r1, r2 = zuc_f(x0, x1, x2, r1, r2)
    s = s[1:] + [zuc_lfsr_work_feedback(s[0], s[4], s[10], s[13], s[15])]
    return s, r1, r2

def snow_mulx(v, c):
    return (((v << 1) ^ c) if (v & 0x80) else (v << 1)) & 0xFF

def snow_mulxpow(v, i, c):
    for _ in range(i): v = snow_mulx(v, c)
    return v

def snow_mulalpha(c):
    return ((snow_mulxpow(c, 23, 0xa9) << 24) | (snow_mulxpow(c, 245, 0xa9) << 16) |
            (snow_mulxpow(c, 48, 0xa9) << 8) | snow_mulxpow(c, 239, 0xa9))

def snow_divalpha(c):
    return ((snow_mulxpow(c, 16, 0xa9) << 24) | (snow_mulxpow(c, 39, 0xa9) << 16) |
            (snow_mulxpow(c, 6, 0xa9) << 8) | snow_mulxpow(c, 64, 0xa9))

def snow_mixcol(b0, b1, b2, b3, c):
    r0 = snow_mulx(b0, c) ^ b1 ^ b2 ^ snow_mulx(b3, c) ^ b3
    r1 = snow_mulx(b0, c) ^ b0 ^ snow_mulx(b1, c) ^ b2 ^ b3
    r2 = b0 ^ snow_mulx(b1, c) ^ b1 ^ snow_mulx(b2, c) ^ b3
    r3 = b0 ^ b1 ^ snow_mulx(b2, c) ^ b2 ^ snow_mulx(b3, c)
    return (r0 << 24) | (r1 << 16) | (r2 << 8) | r3

def snow_s1(w):
    return snow_mixcol(SNOW_SR[(w >> 24) & 0xFF], SNOW_SR[(w >> 16) & 0xFF],
                       SNOW_SR[(w >> 8) & 0xFF], SNOW_SR[w & 0xFF], 0x1b)

def snow_s2(w):
    return snow_mixcol(SNOW_SQ[(w >> 24) & 0xFF], SNOW_SQ[(w >> 16) & 0xFF],
                       SNOW_SQ[(w >> 8) & 0xFF], SNOW_SQ[w & 0xFF], 0x69)

def snow_lfsr_fb(s0, s2, s11):
    return (((s0 << 8) & 0xFFFFFF00) ^ snow_mulalpha((s0 >> 24) & 0xFF) ^
            s2 ^ ((s11 >> 8) & 0x00FFFFFF) ^ snow_divalpha(s11 & 0xFF))

def snow_init(key, iv):
    k = list(struct.unpack(">4I", key))
    v = list(struct.unpack(">4I", iv))
    s = [0]*16
    s[15] = k[3]^v[0]; s[14]=k[2]; s[13]=k[1]; s[12]=k[0]^v[1]
    s[11] = k[3]^M32; s[10]=k[2]^M32^v[2]; s[9]=k[1]^M32^v[3]; s[8]=k[0]^M32
    s[7] = k[3]; s[6]=k[2]; s[5]=k[1]; s[4]=k[0]
    s[3] = k[3]^M32; s[2]=k[2]^M32; s[1]=k[1]^M32; s[0]=k[0]^M32
    r1 = r2 = r3 = 0
    for _ in range(32):
        F = ((s[15] + r1) & M32) ^ r2
        rn = (r2 + (r3 ^ s[5])) & M32
        r3 = snow_s2(r2); r2 = snow_s1(r1); r1 = rn
        s = s[1:] + [snow_lfsr_fb(s[0], s[2], s[11]) ^ F]
    rn = (r2 + (r3 ^ s[5])) & M32
    r3 = snow_s2(r2); r2 = snow_s1(r1); r1 = rn
    s = s[1:] + [snow_lfsr_fb(s[0], s[2], s[11])]
    return s, r1, r2, r3

def serpent_sbox_bitslice(idx, x0, x1, x2, x3):
    S = SERPENT_SBOXES[idx]
    y0 = y1 = y2 = y3 = 0
    for b in range(32):
        n = ((x0 >> b) & 1) | (((x1 >> b) & 1) << 1) | (((x2 >> b) & 1) << 2) | (((x3 >> b) & 1) << 3)
        o = S[n]
        y0 |= (o & 1) << b; y1 |= ((o >> 1) & 1) << b
        y2 |= ((o >> 2) & 1) << b; y3 |= ((o >> 3) & 1) << b
    return y0, y1, y2, y3

def serpent_lt(x0, x1, x2, x3):
    x0 = rol32(x0, 13); x2 = rol32(x2, 3)
    x1 ^= x0 ^ x2; x3 ^= x2 ^ ((x0 << 3) & M32)
    x1 = rol32(x1, 1); x3 = rol32(x3, 7)
    x0 ^= x1 ^ x3; x2 ^= x3 ^ ((x1 << 7) & M32)
    x0 = rol32(x0, 5); x2 = rol32(x2, 22)
    return x0, x1, x2, x3

def _lin_byte(basis, b):
    acc = 0
    for i in range(8):
        if (b >> i) & 1: acc ^= basis[i]
    return acc

def sose_mul_a(x): return (((x << 8) & M32) ^ _lin_byte(SOSE_MULA_BASIS, (x >> 24) & 0xFF))
def sose_div_a(x): return ((x >> 8) ^ _lin_byte(SOSE_DIVA_BASIS, x & 0xFF))

def sose_init(key, iv):
    kbuf = bytearray(key)
    if len(kbuf) < 32:
        kbuf.append(1); kbuf.extend(b"\x00" * (32 - len(kbuf)))
    w = list(struct.unpack("<8I", kbuf))
    for i in range(8, 108):
        w.append(rol32(w[i-8] ^ w[i-5] ^ w[i-3] ^ w[i-1] ^ 0x9E3779B9 ^ (i - 8), 11))
    sk = [serpent_sbox_bitslice((3 - r) % 8, w[8+4*r], w[9+4*r], w[10+4*r], w[11+4*r]) for r in range(25)]
    x0, x1, x2, x3 = struct.unpack("<4I", iv)
    y12 = y18 = None
    for r in range(24):
        k0, k1, k2, k3 = sk[r]
        x0 ^= k0; x1 ^= k1; x2 ^= k2; x3 ^= k3
        x0, x1, x2, x3 = serpent_sbox_bitslice(r % 8, x0, x1, x2, x3)
        x0, x1, x2, x3 = serpent_lt(x0, x1, x2, x3)
        if r == 11: y12 = (x0, x1, x2, x3)
        if r == 17: y18 = (x0, x1, x2, x3)
    k0, k1, k2, k3 = sk[24]
    y24 = (x0 ^ k0, x1 ^ k1, x2 ^ k2, x3 ^ k3)
    s = [y24[3], y24[2], y24[1], y24[0], y18[1], y18[3], y12[3], y12[2], y12[1], y12[0]]
    return s, y18[0], y18[2]

def sose_step4(s, r1, r2):
    s = list(s); fs = []; vs = []
    for _ in range(4):
        mv = (s[1] ^ s[8]) if (r1 & 1) else s[1]
        nr1 = (r2 + mv) & M32
        nr2 = rol32((r1 * 0x54655307) & M32, 7)
        fs.append(((s[9] + nr1) & M32) ^ nr2); vs.append(s[0])
        ns = s[9] ^ sose_div_a(s[3]) ^ sose_mul_a(s[0])
        s = s[1:] + [ns]; r1, r2 = nr1, nr2
    o0, o1, o2, o3 = serpent_sbox_bitslice(2, fs[0], fs[1], fs[2], fs[3])
    return s, r1, r2, [o0 ^ vs[0], o1 ^ vs[1], o2 ^ vs[2], o3 ^ vs[3]]

def rabbit_g(u, v):
    s = (u + v) & M32
    sq = s * s
    return (sq & M32) ^ ((sq >> 32) & M32)

def rabbit_next_state(X, C, b):
    C = list(C)
    for j in range(8):
        t = C[j] + RABBIT_A[j] + b
        b = t >> 32; C[j] = t & M32
    G = [rabbit_g(X[j], C[j]) for j in range(8)]
    Xn = [
        (G[0] + rol32(G[7], 16) + rol32(G[6], 16)) & M32,
        (G[1] + rol32(G[0], 8)  + G[7]) & M32,
        (G[2] + rol32(G[1], 16) + rol32(G[0], 16)) & M32,
        (G[3] + rol32(G[2], 8)  + G[1]) & M32,
        (G[4] + rol32(G[3], 16) + rol32(G[2], 16)) & M32,
        (G[5] + rol32(G[4], 8)  + G[3]) & M32,
        (G[6] + rol32(G[5], 16) + rol32(G[4], 16)) & M32,
        (G[7] + rol32(G[6], 8)  + G[5]) & M32,
    ]
    return Xn, C, b

def rabbit_extract(X):
    s0 = (X[0] & 0xFFFF) ^ (X[5] >> 16); s1 = (X[0] >> 16) ^ (X[3] & 0xFFFF)
    s2 = (X[2] & 0xFFFF) ^ (X[7] >> 16); s3 = (X[2] >> 16) ^ (X[5] & 0xFFFF)
    s4 = (X[4] & 0xFFFF) ^ (X[1] >> 16); s5 = (X[4] >> 16) ^ (X[7] & 0xFFFF)
    s6 = (X[6] & 0xFFFF) ^ (X[3] >> 16); s7 = (X[6] >> 16) ^ (X[1] & 0xFFFF)
    return struct.pack(">8H", s7, s6, s5, s4, s3, s2, s1, s0)

def rabbit_key_setup(key, iv=None):
    K = list(reversed(struct.unpack(">8H", key)))
    X = [0]*8; C = [0]*8; b = 0
    for j in range(8):
        if j % 2 == 0:
            X[j] = (K[(j+1)%8] << 16) | K[j]; C[j] = (K[(j+4)%8] << 16) | K[(j+5)%8]
        else:
            X[j] = (K[(j+5)%8] << 16) | K[(j+4)%8]; C[j] = (K[j] << 16) | K[(j+1)%8]
    for _ in range(4): X, C, b = rabbit_next_state(X, C, b)
    for j in range(8): C[j] ^= X[(j+4)%8]
    if iv is not None:
        v = int.from_bytes(iv, "big")
        lo, hi = v & M32, (v >> 32) & M32
        ia = ((v >> 48) << 16) | ((v >> 16) & 0xFFFF)
        ib = (((v >> 32) & 0xFFFF) << 16) | (v & 0xFFFF)
        C[0]^=lo; C[1]^=ia; C[2]^=hi; C[3]^=ib; C[4]^=lo; C[5]^=ia; C[6]^=hi; C[7]^=ib
        for _ in range(4): X, C, b = rabbit_next_state(X, C, b)
    return X, C, b

def rc6_key_schedule(key, r=20):
    c = max(len(key) // 4, 1)
    L = list(struct.unpack(f"<{c}I", key))
    t = 2*r + 4
    S = [0]*t; S[0] = 0xB7E15163
    for i in range(1, t): S[i] = (S[i-1] + 0x9E3779B9) & M32
    A = B = i = j = 0
    for _ in range(3 * max(c, t)):
        A = S[i] = rol32((S[i] + A + B) & M32, 3)
        B = L[j] = rol32((L[j] + A + B) & M32, (A + B) & 31)
        i = (i + 1) % t; j = (j + 1) % c
    return S

def rc6_encrypt_block(pt, S, r=20):
    A, B, C, D = struct.unpack("<4I", pt)
    B = (B + S[0]) & M32; D = (D + S[1]) & M32
    for i in range(1, r + 1):
        t = rol32((B * (2*B + 1)) & M32, 5)
        u = rol32((D * (2*D + 1)) & M32, 5)
        A = (rol32(A ^ t, u & 31) + S[2*i]) & M32
        C = (rol32(C ^ u, t & 31) + S[2*i + 1]) & M32
        A, B, C, D = B, C, D, A
    A = (A + S[2*r + 2]) & M32; C = (C + S[2*r + 3]) & M32
    return struct.pack("<4I", A, B, C, D)

def cast_f1(D, km, kr):
    I = rol32((km + D) & M32, kr & 31)
    return ((((CAST_S1[(I>>24)&255] ^ CAST_S2[(I>>16)&255]) - CAST_S3[(I>>8)&255]) & M32) + CAST_S4[I&255]) & M32

def cast_f2(D, km, kr):
    I = rol32((km ^ D) & M32, kr & 31)
    return ((((CAST_S1[(I>>24)&255] - CAST_S2[(I>>16)&255]) & M32) + CAST_S3[(I>>8)&255]) & M32) ^ CAST_S4[I&255]

def cast_f3(D, km, kr):
    I = rol32((km - D) & M32, kr & 31)
    return ((((CAST_S1[(I>>24)&255] + CAST_S2[(I>>16)&255]) & M32) ^ CAST_S3[(I>>8)&255]) - CAST_S4[I&255]) & M32

def cast_quad_fwd(A, B, C, D, km, kr):
    C ^= cast_f1(D, km[0], kr[0]); B ^= cast_f2(C, km[1], kr[1])
    A ^= cast_f3(B, km[2], kr[2]); D ^= cast_f1(A, km[3], kr[3])
    return A, B, C, D

def cast_quad_rev(A, B, C, D, km, kr):
    D ^= cast_f1(A, km[3], kr[3]); A ^= cast_f3(B, km[2], kr[2])
    B ^= cast_f2(C, km[1], kr[1]); C ^= cast_f1(D, km[0], kr[0])
    return A, B, C, D

def cast_key_schedule(key):
    kbuf = key + b"\x00" * (32 - len(key))
    A, B, C, D, E, F, G, H = struct.unpack(">8I", kbuf)
    cm, mm, cr, mr = 0x5A827999, 0x6ED9EBA1, 19, 17
    Km, Kr = [], []
    for _ in range(12):
        for _ in range(2):
            tm, tr = [], []
            for _ in range(8):
                tm.append(cm); cm = (cm + mm) & M32
                tr.append(cr); cr = (cr + mr) & 31
            G ^= cast_f1(H, tm[0], tr[0]); F ^= cast_f2(G, tm[1], tr[1])
            E ^= cast_f3(F, tm[2], tr[2]); D ^= cast_f1(E, tm[3], tr[3])
            C ^= cast_f2(D, tm[4], tr[4]); B ^= cast_f3(C, tm[5], tr[5])
            A ^= cast_f1(B, tm[6], tr[6]); H ^= cast_f2(A, tm[7], tr[7])
        Kr.append((A & 31, C & 31, E & 31, G & 31))
        Km.append((H, F, D, B))
    return Km, Kr


# ==================== Strict SLP Parser & Bit-Sliced Evaluator ====================

GATE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*([A-Za-z0-9_]+)\s*(&|\^|~\^)\s*([A-Za-z0-9_]+)$")
OUT_RE = re.compile(r"^OUT\s+([A-Za-z0-9_]+)\s*=\s*([A-Za-z0-9_]+)$")
OP_MAP = {"&": "AND", "^": "XOR", "~^": "XNOR"}


def parse_and_audit_slp(path):
    in_names = None
    out_names = None
    wmap = {}
    gates = []
    out_map = {}
    for raw in path.read_text().splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("INPUTS "):
            in_names = s.split()[1:]
            for i, nm in enumerate(in_names):
                assert nm not in wmap, f"Duplicate input {nm}"
                wmap[nm] = i
        elif s.startswith("OUTPUTS "):
            out_names = s.split()[1:]
        elif s.startswith("OUT "):
            m = OUT_RE.match(s)
            assert m, f"Malformed OUT line: {s}"
            onm, src = m.group(1), m.group(2)
            assert src in wmap, f"Undefined wire {src} in OUT"
            out_map[onm] = wmap[src]
        else:
            m = GATE_RE.match(s)
            assert m, f"Forbidden or malformed gate syntax (NOT gates are forbidden): {s}"
            dst, a, sym, b = m.group(1), m.group(2), m.group(3), m.group(4)
            assert dst not in wmap, f"Redefined wire {dst}"
            assert a in wmap and b in wmap, f"Non-topological wire ref in {s}"
            wid = len(wmap)
            wmap[dst] = wid
            gates.append((OP_MAP[sym], wmap[a], wmap[b]))
    assert in_names is not None and out_names is not None
    assert len(out_map) == len(out_names), "Missing OUTPUT assignments"
    outs = [out_map[nm] for nm in out_names]
    n_in = len(in_names)
    ads = [0] * n_in
    gds = [0] * n_in
    cnt = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, a, b in gates:
        cnt[op] += 1
        ads.append(max(ads[a], ads[b]) + (1 if op == "AND" else 0))
        gds.append(max(gds[a], gds[b]) + 1)
    used = set(outs)
    for idx in range(len(gates) - 1, -1, -1):
        wid = n_in + idx
        if wid in used:
            _, a, b = gates[idx]
            used.add(a); used.add(b)
    dead = sum(1 for idx in range(len(gates)) if (n_in + idx) not in used)
    assert dead == 0, f"{path.name}: found {dead} dead gates!"
    metrics = {
        "inputs": n_in, "outputs": len(outs), "gates": len(gates),
        "and": cnt["AND"], "xor": cnt["XOR"], "xnor": cnt["XNOR"], "not": 0,
        "ad": max((ads[o] for o in outs), default=0),
        "gd": max((gds[o] for o in outs), default=0),
        "dead": dead,
    }
    return n_in, gates, outs, metrics


def eval_slp(n_in, gates, outs, in_ints, mask):
    vals = list(in_ints)
    for op, a, b in gates:
        if op == "AND":
            vals.append(vals[a] & vals[b])
        elif op == "XOR":
            vals.append(vals[a] ^ vals[b])
        else:
            vals.append((vals[a] ^ vals[b]) ^ mask)
    return [vals[o] for o in outs]


def bits_from_int(val, n):
    return [(val >> i) & 1 for i in range(n)]


def pack_vecs(vecs_bits):
    K = len(vecs_bits)
    n_in = len(vecs_bits[0])
    in_ints = [0] * n_in
    for k, vb in enumerate(vecs_bits):
        bk = 1 << k
        for i, b in enumerate(vb):
            if b: in_ints[i] |= bk
    return in_ints, (1 << K) - 1


def mutate_last_gate(gates):
    """Flip the last gate op (XOR<->XNOR or AND->XOR) for fail-closed mutation control."""
    m = list(gates)
    op, a, b = m[-1]
    new_op = "XOR" if op in ("AND", "XNOR") else "XNOR"
    m[-1] = (new_op, a, b)
    return m


# ==================== Verification Dispatch ====================

def check_circuit_and_mutation(name, n_in, gates, outs, test_fn):
    assert test_fn(gates) is True, f"{name}: functional check FAILED!"
    mut_gates = mutate_last_gate(gates)
    assert test_fn(mut_gates) is False, f"{name}: last-gate mutation control FAILED (did not fail closed)!"


def verify_algebraic_theorems():
    """Independently verify intrinsic algebraic identities reported in README."""
    # 1. ZUC S0 = ROL1(Feistel3(F1, F2, F3))
    F1 = [0, 6, 9, 7, 6, 6, 11, 3, 9, 13, 9, 5, 14, 12, 10, 0]
    F2 = [1, 11, 10, 14, 3, 15, 2, 9, 13, 8, 5, 6, 0, 7, 4, 12]
    F3 = [11, 15, 3, 15, 9, 4, 3, 6, 10, 10, 4, 12, 9, 0, 5, 4]
    for x in range(256):
        l, r = x >> 4, x & 15
        a = l ^ F1[r]; b = r ^ F2[a]; c = a ^ F3[b]
        y = (((b << 4) | c) << 1) | (((b << 4) | c) >> 7)
        assert (y & 0xFF) == ZUC_S0[x]
    # 2. SNOW 3G SQ = D_7(D_7(x)) ^ 0x25 over GF(2^8)/0x169
    def gfm(a, b, p=0x169):
        r = 0
        for _ in range(8):
            if b & 1: r ^= a
            hi = a & 0x80; a = (a << 1) & 0xFF
            if hi: a ^= (p & 0xFF)
            b >>= 1
        return r
    def d7(x):
        x2 = gfm(x, x); x3 = gfm(x, x2); t = x3 ^ x2 ^ 1
        return gfm(x, gfm(t, t))
    for x in range(256):
        assert (d7(d7(x)) ^ 0x25) == SNOW_SQ[x]
    # 3. CAST-256 S1..S4 exact ANF degree == 4 on all 128 output bits
    for tab in (CAST_S1, CAST_S2, CAST_S3, CAST_S4):
        for bit in range(32):
            a = [(v >> bit) & 1 for v in tab]
            for i in range(8):
                s = 1 << i
                for j in range(0, 256, 2*s):
                    for k in range(s): a[j+k+s] ^= a[j+k]
            assert max(m.bit_count() for m, c in enumerate(a) if c) == 4


def main():
    t0 = time.time()
    root = pathlib.Path(__file__).resolve().parent
    cdir = root / "circuits"
    idx = json.loads((cdir / "index.json").read_text())
    circuits_meta = idx["circuits"]
    assert idx["circuit_count"] == len(circuits_meta)
    rng = random.Random(20261214)

    # 1. Verify intrinsic algebraic theorems
    verify_algebraic_theorems()
    print("[OK] Intrinsic algebraic theorems verified (ZUC S0 Feistel3, SNOW 3G D_7 o D_7, CAST-256 deg-4)")

    # 2. Parse, audit metrics against index.json, and run functional + mutation tests
    parsed = {}
    for meta in circuits_meta:
        name = meta["name"]
        n_in, gates, outs, metrics = parse_and_audit_slp(cdir / meta["file"])
        for k in ("inputs", "outputs", "gates", "and", "xor", "xnor", "not", "ad", "gd", "dead"):
            assert metrics[k] == meta[k], f"{name}: metric {k} mismatch {metrics[k]} vs {meta[k]}"
        parsed[name] = (n_in, gates, outs, metrics)

    # Helper builders for functional checks
    def make_sbox_test(table, n_in, n_out):
        N = 1 << n_in
        in_i = [sum(((x >> b) & 1) << x for x in range(N)) for b in range(n_in)]
        mask = (1 << N) - 1
        exp_i = [sum(((table[x] >> b) & 1) << x for x in range(N)) for b in range(n_out)]
        def _t(gates):
            return eval_slp(n_in, gates, parsed[cur_name][2], in_i, mask) == exp_i
        return _t

    def make_vec_test(n_in, outs, in_vecs, exp_vecs):
        in_i, mask = pack_vecs(in_vecs)
        exp_i, _ = pack_vecs(exp_vecs)
        def _t(gates):
            return eval_slp(n_in, gates, outs, in_i, mask) == exp_i
        return _t

    sbox_map = {
        "zuc_s0_minand": (ZUC_S0, 8, 8), "zuc_s0_minad": (ZUC_S0, 8, 8),
        "zuc_s1_minand": (ZUC_S1, 8, 8), "zuc_s1_minad": (ZUC_S1, 8, 8),
        "snow3g_sq_minand": (SNOW_SQ, 8, 8),
        "sosemanuk_s2": (SERPENT_SBOXES[2], 4, 4),
        "cast256_s1": (CAST_S1, 8, 32), "cast256_s2": (CAST_S2, 8, 32),
        "cast256_s3": (CAST_S3, 8, 32), "cast256_s4": (CAST_S4, 8, 32),
    }

    for cur_name, (n_in, gates, outs, metrics) in parsed.items():
        if cur_name in sbox_map:
            tab, ni, no = sbox_map[cur_name]
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_sbox_test(tab, ni, no))
        elif cur_name in ("zuc_l1_linear", "zuc_l2_linear", "snow3g_s1_minand", "snow3g_s1_minad",
                          "snow3g_s2_minand", "sosemanuk_trans_minand", "sosemanuk_trans_minad",
                          "rc6_f_minand", "rc6_f_minad"):
            fn = {
                "zuc_l1_linear": zuc_l1, "zuc_l2_linear": zuc_l2,
                "snow3g_s1_minand": snow_s1, "snow3g_s1_minad": snow_s1,
                "snow3g_s2_minand": snow_s2,
                "sosemanuk_trans_minand": lambda v: rol32((v * 0x54655307) & M32, 7),
                "sosemanuk_trans_minad": lambda v: rol32((v * 0x54655307) & M32, 7),
                "rc6_f_minand": lambda v: (v * (2*v + 1)) & M32,
                "rc6_f_minad": lambda v: (v * (2*v + 1)) & M32,
            }[cur_name]
            xs = [0, 1, M32, 0x80000000] + [rng.getrandbits(32) for _ in range(252)]
            check_circuit_and_mutation(cur_name, n_in, gates, outs,
                make_vec_test(n_in, outs, [bits_from_int(x, 32) for x in xs], [bits_from_int(fn(x), 32) for x in xs]))
        elif cur_name.startswith("zuc_lfsr_work_"):
            cs = [(M31, M31, M31, M31, M31), (1, 1, 1, 1, 1), (0, 0, 0, 0, 0)] + [
                tuple(rng.randint(1, M31) for _ in range(5)) for _ in range(253)]
            iv = [sum((bits_from_int(w, 31) for w in c), []) for c in cs]
            ev = [bits_from_int(zuc_lfsr_work_feedback(*c), 31) for c in cs]
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("zuc_step_"):
            taps = [0, 2, 4, 5, 7, 9, 10, 11, 13, 14, 15]
            cs = [([rng.randint(1, M31) for _ in range(16)], rng.getrandbits(32), rng.getrandbits(32)) for _ in range(256)]
            iv, ev = [], []
            for s, r1, r2 in cs:
                iv.append(sum((bits_from_int(s[t], 31) for t in taps), []) + bits_from_int(r1, 32) + bits_from_int(r2, 32))
                x0, x1, x2, x3 = zuc_bit_reorg(s)
                w, nr1, nr2 = zuc_f(x0, x1, x2, r1, r2)
                nf = zuc_lfsr_work_feedback(s[0], s[4], s[10], s[13], s[15])
                ev.append(bits_from_int(w ^ x3, 32) + bits_from_int(nr1, 32) + bits_from_int(nr2, 32) + bits_from_int(nf, 31))
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("snow3g_step_"):
            cs = [tuple(rng.getrandbits(32) for _ in range(8)) for _ in range(256)]
            iv, ev = [], []
            for s0, s2, s5, s11, s15, r1, r2, r3 in cs:
                iv.append(sum((bits_from_int(w, 32) for w in (s0, s2, s5, s11, s15, r1, r2, r3)), []))
                F = ((s15 + r1) & M32) ^ r2
                ev.append(sum((bits_from_int(w, 32) for w in (
                    F ^ s0, (r2 + (r3 ^ s5)) & M32, snow_s1(r1), snow_s2(r2), snow_lfsr_fb(s0, s2, s11))), []))
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("sosemanuk_block4_"):
            cs = [([rng.getrandbits(32) for _ in range(10)], rng.getrandbits(32), rng.getrandbits(32)) for _ in range(256)]
            iv, ev = [], []
            for s, r1, r2 in cs:
                iv.append(sum((bits_from_int(w, 32) for w in s), []) + bits_from_int(r1, 32) + bits_from_int(r2, 32))
                ns, nr1, nr2, z = sose_step4(s, r1, r2)
                ev.append(sum((bits_from_int(w, 32) for w in ns + [nr1, nr2] + z), []))
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("rabbit_g_"):
            cs = [(0, 0), (M32, M32)] + [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(254)]
            iv = [bits_from_int(u, 32) + bits_from_int(v, 32) for u, v in cs]
            ev = [bits_from_int(rabbit_g(u, v), 32) for u, v in cs]
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("rabbit_counter_"):
            cs = [([0]*8, 0), ([M32]*8, 1)] + [([rng.getrandbits(32) for _ in range(8)], rng.randint(0, 1)) for _ in range(254)]
            iv, ev = [], []
            for C, b in cs:
                iv.append(sum((bits_from_int(w, 32) for w in C), []) + [b])
                nc = []; nb = b
                for j in range(8):
                    t = C[j] + RABBIT_A[j] + nb; nb = t >> 32; nc.append(t & M32)
                ev.append(sum((bits_from_int(w, 32) for w in nc), []) + [nb])
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("rabbit_round_"):
            cs = [([rng.getrandbits(32) for _ in range(8)], [rng.getrandbits(32) for _ in range(8)], rng.randint(0, 1)) for _ in range(256)]
            iv, ev = [], []
            for X, C, b in cs:
                iv.append(sum((bits_from_int(w, 32) for w in X + C), []) + [b])
                nX, nC, nb = rabbit_next_state(X, C, b)
                S_int = int.from_bytes(rabbit_extract(nX), "big")
                ev.append(sum((bits_from_int(w, 32) for w in nX + nC), []) + [nb] + bits_from_int(S_int, 128))
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("rc6_round_"):
            cs = [tuple(rng.getrandbits(32) for _ in range(6)) for _ in range(256)]
            iv, ev = [], []
            for A, B, C, D, sk0, sk1 in cs:
                iv.append(sum((bits_from_int(w, 32) for w in (A, B, C, D, sk0, sk1)), []))
                t = rol32((B * (2*B + 1)) & M32, 5); u = rol32((D * (2*D + 1)) & M32, 5)
                An = (rol32(A ^ t, u & 31) + sk0) & M32; Cn = (rol32(C ^ u, t & 31) + sk1) & M32
                ev.append(sum((bits_from_int(w, 32) for w in (B, Cn, D, An)), []))
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("rc6_20r_full_"):
            iv, ev = [], []
            for _ in range(256):
                pt = bytes(rng.getrandbits(8) for _ in range(16))
                key = bytes(rng.getrandbits(8) for _ in range(16))
                S = rc6_key_schedule(key)
                ct = rc6_encrypt_block(pt, S)
                iv.append(sum((bits_from_int(w, 32) for w in list(struct.unpack("<4I", pt)) + S), []))
                ev.append(sum((bits_from_int(w, 32) for w in struct.unpack("<4I", ct)), []))
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("cast256_f"):
            fn = {"1": cast_f1, "2": cast_f2, "3": cast_f3}[cur_name[9]]
            cs = [(rng.getrandbits(32), rng.getrandbits(32), rng.randint(0, 31)) for _ in range(256)]
            iv = [bits_from_int(d, 32) + bits_from_int(km, 32) + bits_from_int(kr, 5) for d, km, kr in cs]
            ev = [bits_from_int(fn(d, km, kr), 32) for d, km, kr in cs]
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        elif cur_name.startswith("cast256_quad_"):
            fn = cast_quad_fwd if "_fwd_" in cur_name else cast_quad_rev
            cs = [([rng.getrandbits(32) for _ in range(4)], [rng.getrandbits(32) for _ in range(4)],
                   [rng.randint(0, 31) for _ in range(4)]) for _ in range(256)]
            iv = [sum((bits_from_int(w, 32) for w in st + km), []) + sum((bits_from_int(r, 5) for r in kr), []) for st, km, kr in cs]
            ev = [sum((bits_from_int(w, 32) for w in fn(*st, km, kr)), []) for st, km, kr in cs]
            check_circuit_and_mutation(cur_name, n_in, gates, outs, make_vec_test(n_in, outs, iv, ev))
        else:
            raise AssertionError(f"Unhandled circuit: {cur_name}")

    print(f"[OK] All {len(parsed)} circuits passed syntax, metric, exhaustive/256-random, and fail-closed mutation checks!")

    # 3. End-to-End Official Primary-Source KATs Executed Directly Through .slp Circuits
    def eval_single(cname, bit_list):
        ni, gs, os_, _ = parsed[cname]
        out_bits = eval_slp(ni, gs, os_, bit_list, 1)
        return out_bits

    # (a) ZUC-128 3GPP TS 35.222 KATs #1, #2, #3 via zuc_step_minand & zuc_step_minad
    zuc_kats = [
        (bytes(16), bytes(16), bytes.fromhex("27bede74018082da")),
        (b"\xff"*16, b"\xff"*16, bytes.fromhex("0657cfa07096398b")),
        (bytes.fromhex("3d4c4be96a82fdaeb58f641db17b455b"),
         bytes.fromhex("84319aa8de6915ca1f6bda6bfbd8c766"), bytes.fromhex("14f1c2723279c419")),
    ]
    taps = [0, 2, 4, 5, 7, 9, 10, 11, 13, 14, 15]
    for cname in ("zuc_step_minand", "zuc_step_minad"):
        for key, iv, exp_ks in zuc_kats:
            s, r1, r2 = zuc_init(key, iv)
            got = bytearray()
            for _ in range(2):
                inp = sum((bits_from_int(s[t], 31) for t in taps), []) + bits_from_int(r1, 32) + bits_from_int(r2, 32)
                ob = eval_single(cname, inp)
                z = sum(ob[b] << b for b in range(32))
                r1 = sum(ob[32+b] << b for b in range(32))
                r2 = sum(ob[64+b] << b for b in range(32))
                f = sum(ob[96+b] << b for b in range(31))
                got.extend(struct.pack(">I", z))
                s = s[1:] + [f]
            assert bytes(got) == exp_ks
    print("[OK] ZUC-128 end-to-end 3GPP TS 35.222 KATs (3/3 x 2 profiles via .slp)")

    # (b) SNOW 3G 3GPP TS 35.217 KATs #1, #2, #3 via snow3g_step_minand & snow3g_step_minad
    snow_kats = [
        (bytes.fromhex("2bd6459f82c5b300952c49104881ff48"), bytes.fromhex("ea024714ad5c4d84df1f9b251c0bf45f"), bytes.fromhex("abee97047ac31373")),
        (bytes.fromhex("8ce33e2cc3c0b5fc1f3de8a6dc66b1f3"), bytes.fromhex("d3c5d592327fb11cde551988ceb2f9b7"), bytes.fromhex("eff8a342f751480f")),
        (bytes.fromhex("4035c6680af8c6d1a8ff8667b1714013"), bytes.fromhex("62a540981ba6f9b74592b0e78690f71b"), bytes.fromhex("a8c874a97ae7c4f8")),
    ]
    for cname in ("snow3g_step_minand", "snow3g_step_minad"):
        for key, iv, exp_ks in snow_kats:
            s, r1, r2, r3 = snow_init(key, iv)
            got = bytearray()
            for _ in range(2):
                inp = sum((bits_from_int(w, 32) for w in (s[0], s[2], s[5], s[11], s[15], r1, r2, r3)), [])
                ob = eval_single(cname, inp)
                z, r1, r2, r3, fb = [sum(ob[32*j+b] << b for b in range(32)) for j in range(5)]
                got.extend(struct.pack(">I", z))
                s = s[1:] + [fb]
            assert bytes(got) == exp_ks
    print("[OK] SNOW 3G end-to-end 3GPP TS 35.217 KATs (3/3 x 2 profiles via .slp)")

    # (c) SOSEMANUK eSTREAM official KAT via sosemanuk_block4_minand & minad
    exp_sose = bytes.fromhex("FE81D2162C9A100D04895C454A77515BBE6A431A935CB90E2221EBB7EF502328")
    for cname in ("sosemanuk_block4_minand", "sosemanuk_block4_minad"):
        s, r1, r2 = sose_init(bytes.fromhex("A7C083FEB7"), bytes.fromhex("00112233445566778899AABBCCDDEEFF"))
        got = bytearray()
        for _ in range(2):
            inp = sum((bits_from_int(w, 32) for w in s + [r1, r2]), [])
            ob = eval_single(cname, inp)
            words = [sum(ob[32*j+b] << b for b in range(32)) for j in range(16)]
            s, r1, r2, z = words[:10], words[10], words[11], words[12:16]
            got.extend(struct.pack("<4I", *z))
        assert bytes(got) == exp_sose
    print("[OK] SOSEMANUK end-to-end eSTREAM official KAT (2 profiles via .slp)")

    # (d) Rabbit RFC 4503 Appendix A.1 & A.2 KATs via rabbit_round_minand & minad
    rab_kats = [
        (bytes(16), None, [bytes.fromhex("B15754F036A5D6ECF56B45261C4AF702"), bytes.fromhex("88E8D815C59C0C397B696C4789C68AA7")]),
        (bytes(16), bytes(8), [bytes.fromhex("C6A7275EF85495D87CCD5D376705B7ED")]),
        (bytes(16), bytes.fromhex("C373F575C1267E59"), [bytes.fromhex("1FCD4EB9580012E2E0DCCC9222017D6D")]),
    ]
    for cname in ("rabbit_round_minand", "rabbit_round_minad"):
        for key, iv, exp_blocks in rab_kats:
            X, C, b = rabbit_key_setup(key, iv)
            for exp_blk in exp_blocks:
                inp = sum((bits_from_int(w, 32) for w in X + C), []) + [b]
                ob = eval_single(cname, inp)
                X = [sum(ob[32*j+i] << i for i in range(32)) for j in range(8)]
                C = [sum(ob[256+32*j+i] << i for i in range(32)) for j in range(8)]
                b = ob[512]
                S_int = sum(ob[513+i] << i for i in range(128))
                assert S_int.to_bytes(16, "big") == exp_blk
    print("[OK] Rabbit end-to-end RFC 4503 Appendix A.1 & A.2 KATs (3/3 x 2 profiles via .slp)")

    # (e) RC6-32/20 Rivest AES-submission KATs directly via rc6_20r_full_minand & minad
    rc6_kats = [
        (bytes(16), bytes(16), bytes.fromhex("8FC3A53656B1F778C129DF4E9848A41E")),
        (bytes.fromhex("02132435465768798A9BACBDCEDFE0F1"), bytes.fromhex("0123456789ABCDEF0112233445566778"), bytes.fromhex("524E192F4715C6231F51F6367EA43F18")),
        (bytes(16), bytes(32), bytes.fromhex("8f5fbd0510d15fa893fa3fda6e857ec2")),
    ]
    for cname in ("rc6_20r_full_minand", "rc6_20r_full_minad"):
        for pt, key, exp_ct in rc6_kats:
            S = rc6_key_schedule(key)
            inp = sum((bits_from_int(w, 32) for w in list(struct.unpack("<4I", pt)) + S), [])
            ob = eval_single(cname, inp)
            got_w = [sum(ob[32*j+i] << i for i in range(32)) for j in range(4)]
            assert struct.pack("<4I", *got_w) == exp_ct
    print("[OK] RC6-32/20 end-to-end Rivest AES-submission KATs (3/3 x 2 profiles via full 20-round .slp)")

    # (f) CAST-256 RFC 2612 Appendix A KEYSIZE=128 KAT via cast256_quad_fwd (6x) + cast256_quad_rev (6x)
    Km, Kr = cast_key_schedule(bytes.fromhex("2342bb9efa38542c0af75647f29f615d"))
    exp_r1 = bytes.fromhex("e2c604af966715811b377f12de19e459")
    exp_r6 = bytes.fromhex("bdea3985cd08c7902096561b76f20944")
    exp_ct = bytes.fromhex("c842a08972b43d20836c91d1b7530f6b")
    for suf in ("minand", "minad"):
        st = [0, 0, 0, 0]
        for i in range(12):
            cname = f"cast256_quad_fwd_{suf}" if i < 6 else f"cast256_quad_rev_{suf}"
            inp = sum((bits_from_int(w, 32) for w in st + list(Km[i])), []) + sum((bits_from_int(r, 5) for r in Kr[i]), [])
            ob = eval_single(cname, inp)
            st = [sum(ob[32*j+b] << b for b in range(32)) for j in range(4)]
            if i == 0: assert struct.pack(">4I", *st) == exp_r1
            if i == 5: assert struct.pack(">4I", *st) == exp_r6
        assert struct.pack(">4I", *st) == exp_ct
    print("[OK] CAST-256 end-to-end RFC 2612 Appendix A KAT (all 12 quad-rounds x 2 profiles via .slp)")

    print(f"\nALL CHECKS PASSED (47/47 circuits, 0 NOT, 0 dead, all 6 official KAT suites) in {time.time()-t0:.2f}s!")


if __name__ == "__main__":
    main()
