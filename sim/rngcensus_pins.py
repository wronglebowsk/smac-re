"""B89 rng census pins (generated from the shard scan; see sim/rngcensus.py).

SITE_KEYS is the ordered site-key tuple `<shard>:<line>:<role>` over all 42
ghidra_out shards; DIGEST_PIN is sha16 of the canonical smac-rngcensus/1 blob.
"""

SITE_KEYS = (
    "001:10431:lcg_draw", "002:11525:crt_rand", "009:9436:lcg_draw", "009:9445:lcg_draw",
    "011:5801:lcg_draw", "012:1162:crt_rand", "012:1239:crt_rand", "012:2078:crt_rand",
    "012:2769:crt_rand", "012:3002:lcg_draw", "012:7811:lcg_draw", "012:7815:lcg_draw",
    "012:7819:lcg_draw", "012:7824:lcg_draw", "012:11710:lcg_draw", "012:11769:lcg_draw",
    "012:21785:crt_rand", "012:21873:crt_rand", "012:21882:crt_rand", "012:22658:crt_rand",
    "012:22910:crt_rand", "012:22923:crt_rand", "012:22934:crt_rand", "012:23662:crt_rand",
    "012:23735:crt_rand", "012:23804:crt_rand", "012:23897:crt_rand", "012:23904:crt_rand",
    "012:24074:crt_rand", "012:24082:crt_rand", "012:24261:crt_rand", "012:29209:crt_rand",
    "012:31460:crt_rand", "012:32491:crt_rand", "012:32797:crt_rand", "012:32805:crt_rand",
    "012:33356:crt_rand", "012:33419:crt_rand", "012:34769:crt_rand", "013:5484:lcg_draw",
    "013:8179:lcg_seed", "013:8185:lcg_draw", "013:8192:lcg_draw", "013:8209:lcg_draw",
    "013:8244:lcg_draw", "013:8279:lcg_draw", "013:8419:lcg_draw", "013:8560:lcg_draw",
    "013:8581:lcg_draw", "013:8601:lcg_draw", "013:8602:lcg_draw", "013:9393:crt_rand",
    "013:9401:crt_rand", "013:9514:crt_rand", "013:9522:crt_rand", "013:9570:crt_rand",
    "013:9578:crt_rand", "013:18949:lcg_draw", "013:22784:lcg_draw", "013:22964:lcg_draw",
    "013:22997:lcg_draw", "013:23015:lcg_draw", "013:23204:lcg_draw", "013:23238:lcg_draw",
    "013:24434:lcg_draw", "013:24477:lcg_draw", "013:24590:lcg_draw", "013:24696:lcg_draw",
    "013:24795:lcg_draw", "013:24915:lcg_draw", "013:24986:lcg_draw", "013:25050:lcg_draw",
    "013:25144:lcg_draw", "013:25190:lcg_draw", "013:25480:lcg_draw", "013:25705:lcg_draw",
    "013:26304:lcg_draw", "013:26417:lcg_draw", "013:26490:lcg_draw", "013:26859:lcg_draw",
    "013:26908:lcg_draw", "013:27628:lcg_draw", "013:27646:lcg_draw", "013:27678:lcg_draw",
    "013:28777:lcg_draw", "013:29111:lcg_draw", "013:30648:lcg_draw", "013:30649:lcg_draw",
    "013:31844:lcg_draw", "013:31907:lcg_draw", "013:31985:lcg_draw", "013:32708:lcg_draw",
    "013:32864:lcg_draw", "013:32887:lcg_draw", "013:33441:lcg_draw", "013:33530:lcg_draw",
    "013:33548:lcg_draw", "013:33553:lcg_draw", "013:33556:lcg_draw", "013:33668:lcg_draw",
    "013:33673:lcg_draw", "013:34283:lcg_draw", "013:34286:lcg_draw", "013:34289:lcg_draw",
    "013:34290:lcg_draw", "013:34294:lcg_draw", "013:34402:lcg_draw", "013:34622:lcg_draw",
    "013:34654:lcg_draw", "013:34667:lcg_draw", "014:526:crt_rand", "014:540:crt_rand",
    "014:775:crt_rand", "014:803:crt_rand", "014:1029:crt_rand", "014:1344:crt_rand",
    "014:1350:crt_rand", "014:1644:crt_rand", "014:1766:lcg_draw", "014:1819:lcg_draw",
    "014:1827:lcg_draw", "014:5444:crt_rand", "014:5493:crt_rand", "014:5519:crt_rand",
    "014:5535:crt_rand", "014:5863:crt_rand", "014:14357:crt_rand", "014:14511:crt_rand",
    "014:14527:crt_rand", "014:14569:crt_rand", "014:14587:crt_rand", "014:14692:crt_rand",
    "014:14712:crt_rand", "014:14760:crt_rand", "014:14777:crt_rand", "014:14785:crt_rand",
    "014:14991:crt_rand", "014:15019:crt_rand", "014:15037:crt_rand", "014:15073:crt_rand",
    "014:15110:crt_rand", "014:15117:crt_rand", "014:15159:crt_rand", "014:15228:crt_rand",
    "014:15312:crt_rand", "014:15367:crt_rand", "014:15422:crt_rand", "014:15478:crt_rand",
    "014:15492:crt_rand", "014:15629:crt_rand", "014:24494:crt_rand", "014:24687:crt_rand",
    "014:24702:crt_rand", "014:24981:crt_rand", "014:24999:crt_rand", "014:25013:crt_rand",
    "014:25941:lcg_seed", "014:27301:lcg_draw", "014:27449:crt_rand", "014:27462:crt_rand",
    "014:27494:crt_rand", "014:27642:crt_rand", "014:28619:lcg_draw", "015:1293:crt_rand",
    "015:1304:crt_rand", "015:1311:crt_rand", "015:1692:crt_rand", "015:2029:lcg_draw",
    "015:2035:crt_rand", "015:2484:crt_rand", "015:6812:crt_rand", "015:6817:lcg_seed",
    "015:6822:lcg_draw", "015:6824:lcg_seed", "015:6829:crt_rand", "015:7213:crt_rand",
    "015:7485:crt_rand", "015:7490:lcg_seed", "015:7491:lcg_draw", "015:7493:lcg_seed",
    "015:13040:crt_rand", "015:14378:crt_rand", "015:14611:crt_rand", "015:15216:crt_rand",
    "015:15335:crt_rand", "015:15344:crt_rand", "015:15595:crt_rand", "015:15597:crt_rand",
    "015:15603:crt_rand", "015:15609:crt_rand", "015:15615:crt_rand", "015:15702:crt_rand",
    "015:15818:crt_rand", "015:15835:crt_rand", "015:16257:crt_rand", "015:16268:crt_rand",
    "015:16272:crt_rand", "015:16282:crt_rand", "015:16286:crt_rand", "015:16292:crt_rand",
    "015:16304:crt_rand", "015:16312:crt_rand", "015:16325:crt_rand", "015:16337:crt_rand",
    "015:16340:crt_rand", "015:16716:crt_rand", "015:16888:crt_rand", "015:16890:crt_rand",
    "015:16949:crt_rand", "015:16972:crt_rand", "015:17002:crt_rand", "015:22077:crt_rand",
    "015:22082:lcg_draw", "015:22208:lcg_draw", "015:23066:crt_rand", "015:23956:crt_rand",
    "015:24394:crt_rand", "015:24467:crt_rand", "015:24477:crt_rand", "015:24499:crt_rand",
    "015:24514:crt_rand", "015:24557:crt_rand", "015:24567:crt_rand", "015:24912:crt_rand",
    "015:24978:crt_rand", "015:25053:crt_rand", "015:25061:crt_rand", "015:25193:lcg_seed",
    "015:25194:lcg_draw", "015:25209:lcg_draw", "015:25337:lcg_draw", "015:25579:lcg_seed",
    "015:25593:lcg_draw", "015:25594:lcg_draw", "015:25637:lcg_draw", "015:26511:crt_rand",
    "015:26520:crt_rand", "015:26529:crt_rand", "015:26538:crt_rand", "015:26569:lcg_seed",
    "015:26698:crt_rand", "015:26707:crt_rand", "015:26807:crt_rand", "015:26818:crt_rand",
    "015:26944:crt_rand", "015:26953:crt_rand", "015:27016:crt_rand", "015:27017:crt_rand",
    "015:27061:crt_rand", "015:27071:crt_rand", "015:27190:crt_rand", "015:27201:crt_rand",
    "015:27256:crt_rand", "015:27297:crt_rand", "015:27307:crt_rand", "015:27366:crt_rand",
    "015:27486:crt_rand", "015:27495:crt_rand", "015:27601:crt_rand", "015:27611:crt_rand",
    "015:27726:crt_rand", "015:27736:crt_rand", "015:27830:crt_rand", "015:27839:crt_rand",
    "015:27949:crt_rand", "015:27959:crt_rand", "015:28019:crt_rand", "015:28020:crt_rand", "015:28070:crt_rand",
    "015:28104:crt_rand", "018:4881:lcg_draw", "021:28:lcg_state",
)

ROLE_COUNTS = {"lcg_seed": 9, "lcg_draw": 92, "crt_rand": 170, "lcg_state": 1}
DISTINCT_FNS = 91
FUNCTIONS_PIN = 10284
TOP_LEVEL_PIN = 15
CONDITIONAL_PIN = 257
CONTEXT_DIGEST_PIN = "237cf8e0fe8e8f9b"
DIGEST_PIN = "ae0194d0912143e7"
BLOB_BYTES_PIN = 48266
DEF_KEYS = (("shard_021.c", 15, "lcg_seed", "0x625ad4"),
            ("shard_021.c", 34, "lcg_draw", "0x625af1"),
            ("shard_023.c", 213, "crt_rand", "0x64c6f0"))
# ==== PINS-END ====
