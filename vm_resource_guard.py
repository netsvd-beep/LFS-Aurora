"""Independent VM admission checks; GPU model serialization is unrelated."""
import subprocess

def vm_admission(memory_mib=8192, vcpus=6, minimum_host_available_mib=4096):
    if memory_mib<1024 or vcpus<1: return False,'invalid request'
    try:
        data={}
        with open('/proc/meminfo') as f:
            for line in f:
                k,_,v=line.partition(':');data[k]=int(v.strip().split()[0])//1024
        available=data['MemAvailable']
        if available-memory_mib<minimum_host_available_mib:
            return False,'insufficient available RAM: %s MiB'%available
        import os
        cpu=os.cpu_count() or 1
        if vcpus>cpu:return False,'vCPU request exceeds host logical CPUs'
        return True,'host available %s MiB, logical CPUs %s'%(available,cpu)
    except (OSError,ValueError,KeyError) as exc:
        return False,'resource probe failed: '+repr(exc)
