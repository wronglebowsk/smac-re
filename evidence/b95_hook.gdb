set pagination off
set confirm off
set breakpoint pending on
handle SIGSTOP nostop noprint pass
handle SIGCONT nostop noprint pass
set $ptd = 0
break *0x5804b6
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5804b6 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x5804c7
commands
silent
printf "LCG_INIT state0x999fa0=0x%08x (%u)\n", *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0
printf "BOUNDARY t=0 year=%u round=%u crt=0x%08x (%u) lcg=0x%08x (%u) ptd=0x%08x src=seed\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)($ptd+0x14), *(unsigned int*)($ptd+0x14), *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0, $ptd
continue
end
break *0x5804c1
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5804c1 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x5b0a01
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5b0a01 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x5b0a07
commands
silent
printf "LCG_CLIMATE state0x999fa0=0x%08x (%u)\n", *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0
continue
end
break *0x5907f5
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=5907f5 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x591051
commands
silent
set $eax = 0x12345678
printf "TIMEHOOK site=591051 forced=0x%08x (%u)\n", $eax, $eax
continue
end
break *0x64c6ee
commands
silent
printf "CRT_SRAND state=0x%08x (%u)\n", *(unsigned int*)($eax+0x14), *(unsigned int*)($eax+0x14)
set $ptd = $eax
continue
end
break *0x51f554
commands
silent
printf "BOUNDARY year=%u round=%u crt=0x%08x (%u) lcg=0x%08x (%u) ptd=0x%08x src=yearstore\n", *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)($ptd+0x14), *(unsigned int*)($ptd+0x14), *(unsigned int*)0x999fa0, *(unsigned int*)0x999fa0, $ptd
continue
end
continue
