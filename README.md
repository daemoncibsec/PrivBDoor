# Summary
A bad-designed backdoor that isn't detected by Windows Defender when executed, and when implanted, grants privileged remote command execution to the attacker everytime an executable is run using the "Run As Administrator" (runas) option. NOTE: Kept it simple and easily detectable for the sake of not causing damage on infected systems. At Defender's eyes it's a harmless binary, at the eyes of a competent forensic analyst it creates obvious IoCs. Don't use for real attacks, because it's not reliable either.

## Explanation
The malware is pretty straight forward and doesn't perform any fancy stuff. I got inspired from reading a bit if information from the "Trickbot" family (which modified some Windows Registry subkeys to gain persistance) and decided to create some persistance mechanism like the ones these used. Also, to learn a bit of C++ focused on maldev (I'm currently taking a C++ course at the time of writing this). The result was the code written in this repository.

The first thing it does is specify the subkey we will attack, which in this case is `HKEY_LOCAL_MACHINE\SOFTWARE\Classes\exefile\shell\runas\command` (this subkey tells Windows what to execute when we hit the "Run As Administrator" button) and then check if it exists. If it does, then the malware proceeds to open the subkey and modify it's value to a command that performs two things:

- First, runs the desired application (we're polite enough not to interrupt the user's activities)
- Afterwards runs a powershell script that creates two firewall rules that allow all traffic running under the port **8080** and listens for connections to the port **8080**. Then waits a command, the script executes it using `Invoke-Expression` in powershell and returns the output. Then the script ends and the backdoor execution flow it's completed.

In order for the backdoor to execute, it is required to meet the two requirements listed below

1. Execute the malware with administrator privileges to implant the backdoor
2. Execute any executable with administrator privileges

This will trigger the backdoor and if all steps in the powershell script succeed, the attacker will receive a connection from the victim waiting a command to send, execute and return the output. The powershell script only allows to execute one command and then stops it's execution. Below I'll clarify the purpose of the file `connect.py`.

## Testing
The file named as `connect.py` serves the only purpose of gathering the connection, send the command to execute and retrieve it's output. In order to use this script, the `pwntools` library is required, though you can use other tools like **netcat** to connect to the target. In order to specify the target, it is needed to edit the script and idd inside the `HOST` variable the IP address of the target (e.g. "192.168.1.5"). The `PORT` variable isn't necessary to edit unless you plan on chaging the powershell script to connect through another port. When prepared, just execute the command and wait around a minute to obtain the connection (it is really slow because the script has to set the firewall rules before starting the listener).

```python
python3 connect.py
```

## Cleaning the system
Once executed, you'll see the script leaves the system vulnerable because of the firewall rules and the backdoor executing everytime you run something as administrator. I recommend testing this in a virtual environment, but if you've executed this on you PC, here's how to fix it.

1. Press `Windows + R` and write `regedit`. Open the registry editor and look for the `Computer\HKEY_LOCAL_MACHINE\SOFTWARE\Classes\exefile\shell\runas\command` subkey. If the subkey in `(Default)` isn't `"%1" %*`, change it to `"%1" %*` so you get rid of the backdoor.
2. Open **Powershell** as administrator (don't worry, you removed the backdoor in the previous step) and execute this command to look for the two rules the script creates. If you see some rules called `TCP 8080 - ALLOW ALL INBOUND` and/or `TCP 8080 - ALLOW ALL OUTBOUND`, proceed with the following steps.

```powershell
Get-NetFirewallRule -DisplayName "*8080*" | Format-Table DisplayName, Direction, Action, Enabled
```

3. Execute the following commands to get rid of the firewall rules.

```powershell
Remove-NetFirewallRule -DisplayName "TCP 8080 - ALLOW ALL INBOUND"
Remove-NetFirewallRule -DisplayName "TCP 8080 - ALLOW ALL OUTBOUND"
```

## Known issues
- When the victim is prompted with the UAC, instead of appearing the desired application to run as administrator, it'll appear the `Command Prompt`. This doesn't affect the backdoor at all but will give the victim a clue about the infection.
- Leaves many IoCs.

## Contributing
Contributing

If you want to be part of this project, you can contact me via this email or instagram:

- daemoncibsec@gmail.com
- [da3m0nsec](https://www.instagram.com/da3m0nsec/)

## Authors
- [@daemoncibsec](https://www.github.com/daemoncibsec)
