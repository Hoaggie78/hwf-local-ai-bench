#!/usr/bin/env python3
"""Will my computer do it? Looks at this computer's memory and graphics card and says which size of AI model and
which free app to try. Installs nothing, sends nothing anywhere.

    python3 bench/check.py
"""
import platform
import subprocess


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def facts():
    system = platform.system()
    mem, chip, apple = 0, platform.processor() or platform.machine(), False
    if system == "Darwin":
        chip = run(["sysctl", "-n", "machdep.cpu.brand_string"]) or chip
        mem = int(run(["sysctl", "-n", "hw.memsize"]) or 0) // 2**30
        apple = "Apple" in chip
    elif system == "Linux":
        try:
            mem = int(open("/proc/meminfo").readline().split()[1]) // 2**20
            chip = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), chip)
        except Exception:
            pass
    elif system == "Windows":
        mem = int(run(["powershell", "-c", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"]) or 0) // 2**30
        chip = run(["powershell", "-c", "(Get-CimInstance Win32_Processor).Name"]) or chip
    gpus = []
    out = run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    for line in out.splitlines():
        name, vram = [x.strip() for x in line.split(",")]
        gpus.append((name, int(vram) // 1024))
    return system, chip, mem, apple, gpus


def advice(system, chip, mem, apple, gpus):
    lines = []
    if apple:
        size = ("a 26–35B mixture-of-experts or a 27–32B" if mem >= 48 else "12–14B" if mem >= 32
                else "7–9B" if mem >= 16 else "3–4B")
        lines.append(f"Mac with {mem} GB shared memory: try a {size} model (4-bit) in LM Studio or Ollama.")
        if mem < 16:
            lines.append("8 GB Macs are fine for short jobs (sorting emails, short replies); long documents will be slow.")
    elif gpus:
        name, vram = max(gpus, key=lambda g: g[1])
        size = "12–14B" if vram >= 16 else "7–9B" if vram >= 8 else "3–4B"
        lines.append(f"NVIDIA {name} with {vram} GB: try a {size} model in LM Studio or Ollama.")
        lines.append("Older or smaller NVIDIA cards: also try Kindi (github.com/ahtx/kindi, Linux or Windows with WSL2); "
                     "its published tests run larger models on cheap cards faster than llama.cpp.")
    else:
        lines.append(f"No graphics card found; {mem} GB of memory. Small models (2–4B) work in LM Studio for short jobs.")
        if mem >= 32:
            lines.append("With 32 GB or more, Kindi's CPU engine can run a 35B mixture-of-experts model at usable speed on "
                         "a modern desktop processor (see its published tests).")
    lines.append("Check the real timings for machines like yours in RESULTS.md before buying anything.")
    return lines


if __name__ == "__main__":
    f = facts()
    system, chip, mem, apple, gpus = f
    print(f"This computer: {chip}, {mem} GB memory, {system}" + (f", graphics: {', '.join(f'{n} ({v} GB)' for n, v in gpus)}" if gpus else ""))
    for line in advice(*f):
        print("- " + line)
