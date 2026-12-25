import os, sys, time, tempfile, subprocess
import comtypes.client as cc
cc.GetModule("UIAutomationCore.dll")
from comtypes.gen import UIAutomationClient as U
A = cc.CreateObject("{ff48dba4-60ef-4201-aa87-54103eef594e}", interface=U.IUIAutomation)
d = tempfile.mkdtemp(); os.startfile(d); time.sleep(8); os.startfile("ms-settings:display"); time.sleep(10)
root = A.GetRootElement(); true = A.CreateTrueCondition(); kids = root.FindAll(U.TreeScope_Children, true)
button = A.CreatePropertyCondition(U.UIA_ControlTypePropertyId, U.UIA_ButtonControlTypeId); split = A.CreatePropertyCondition(U.UIA_ControlTypePropertyId, U.UIA_SplitButtonControlTypeId)
print(sys.getwindowsversion())
for i in range(kids.Length):
    w = kids.GetElement(i); print("WINDOW", w.CurrentClassName, "|", w.CurrentName)
    if w.CurrentClassName not in ("CabinetWClass", "ApplicationFrameWindow"): continue
    got = w.FindAll(U.TreeScope_Descendants, A.CreateOrCondition(button, split))
    for n in range(min(got.Length, 40)):
        e = got.GetElement(n); print("   ", repr(e.CurrentName), "| id", repr(e.CurrentAutomationId), "| class", e.CurrentClassName, "| enabled", e.CurrentIsEnabled)
