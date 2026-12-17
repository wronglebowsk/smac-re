set pagination off
set confirm off
set breakpoint pending on
handle SIGSTOP nostop noprint pass
handle SIGCONT nostop noprint pass
handle SIGUSR1 nostop noprint pass
handle SIGUSR2 nostop noprint pass
handle SIGPIPE nostop noprint pass
handle SIGALRM nostop noprint pass
handle SIGCHLD nostop noprint pass
handle SIGIO nostop noprint pass
handle SIGURG nostop noprint pass
handle SIGWINCH nostop noprint pass
handle SIGVTALRM nostop noprint pass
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
break *0x625ad4
commands
silent
printf "LCG_SEED call=625ad4 arg=0x%08x (%u) ret=0x%08x year=%u round=%u lcg_before=0x%08x\n", *(unsigned int*)($esp+4), *(unsigned int*)($esp+4), *(unsigned int*)$esp, *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)0x999fa0
continue
end
break *0x625a0f
commands
silent
if $ecx == 0x999fa0
printf "DRAWCALL call=625a0f ecx=0x%08x w0=0x%08x w1=0x%08x w2=0x%08x w4=0x%08x lo=%u hi=%u year=%u round=%u lcg_before=0x%08x\n", (unsigned int)$ecx, *(unsigned int*)$esp, *(unsigned int*)($esp+4), *(unsigned int*)($esp+8), *(unsigned int*)($esp+0x10), *(unsigned int*)($esp+4), *(unsigned int*)($esp+8), *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)0x999fa0
end
continue
end
break *0x625a89
commands
silent
if $ecx == 0x999fa0
printf "LCGSTEP call=625a89 ecx=0x%08x w0=0x%08x w1=0x%08x w2=0x%08x year=%u round=%u lcg_before=0x%08x\n", (unsigned int)$ecx, *(unsigned int*)$esp, *(unsigned int*)($esp+4), *(unsigned int*)($esp+8), *(unsigned int*)0x985b00, *(unsigned int*)0x985afc, *(unsigned int*)0x999fa0
end
continue
end
continue
