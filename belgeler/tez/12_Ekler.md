# Ekler (Appendices)

<!-- Bu dosya kodlar/analiz/tez_ekler.py ile uretilir; elle degistirmeyin. -->

## Ek A. Tekrarlanabilirlik bilgileri

Kod, veri hazırlama ve analiz betikleri, karar kaydı (`belgeler/KARARLAR.md`) ve denetim betikleri https://github.com/abdulkerim-han/sigma-llm-onarim adresindeki depodadır.
Bütün tablolar deneme kayıtlarından betiklerle üretilir; denetim betikleri her sayıyı kayıtlardan bağımsız olarak yeniden hesaplar.

| Öğe | Değer |
|---|---|
| Olay kaynağı | Splunk Attack Data, Sysmon Event ID 1; havuz özeti `3807bf1dd02adcc2…` (depo commit'i kaydedilmedi) |
| Veri bölmesi | kaynak dosya düzeyinde %60/%20/%20, tohum 42; davranış = (bölüm, Image, CommandLine) |
| SigmaHQ (eğitim kuralları) | commit `ddf1d4f87fd283513ac1dbf7e178c8a4064047df` |
| SigmaHQ (3b ve K-53 geçmiş taraması) | HEAD `f4a212d3…` (K-50) |
| Yazılım | Python 3.13, pySigma 2.0.1, pySigma-backend-sqlite 2.1.1, sigma-cli 3.1.0; Ollama 0.40.22 (Kaggle ve Colab kayıtlarında; yerel ortamda 15.12.2026'da okundu, Kasım koşularının tarihinde kaydedilmemişti) |
| Üretim ayarları | sıcaklık 0,7; bağlam 8.192; en fazla 1.500 belirteç; 3 tekrar; deneme tohumu `sha1(iş|tekrar)` ilk 8 onaltılık hane |
| İnce ayar | QLoRA, r = 16, alpha = 16, 2 epok, lr 2·10⁻⁴, tohum 20261128; Kasım: Colab T4; K-53: Kaggle T4 x2, Unsloth 2026.12.10 |
| İstatistik | kesin Wilcoxon, Holm (aile içinde), yüzdelik bootstrap B = 10.000, numpy `default_rng(20261114)` |

**Tablo A.1. Model özetleri**

| Model | Özet |
|---|---|
| `llama3.1:8b` | Ollama `46e0c10c039e` |
| `phi4-mini` | Ollama `78fad5d182a7` |
| `gemma3:1b` | Ollama `97558784bdc9` |
| `gemma3:4b` | Ollama `68ceab7e468a` |
| `gemma3:12b` | Ollama `b92b218582c5` |
| `llama3.1-sigma (sentetik Llama-LoRA)` | Ollama `22c4d086e5d2` |
| `phi4-mini-sigma (sentetik Phi-LoRA)` | Ollama `9ee5de82658f` |
| K-53 `bozmasiz` | GGUF sha256 `369f6e05a656…` |
| K-53 `gercek_yok` | GGUF sha256 `9ff1cd3b3f96…` |
| K-53 `geri_bildirimsiz` | GGUF sha256 `223329af7552…` |
| K-53 `tam` | GGUF sha256 `a5a944f657a9…` |
| K-53 `tam_r8` | GGUF sha256 `831f840499bd…` |
| K-53 `v1_boyu` | GGUF sha256 `88ee3763764c…` |
| K-53 `veri_25` | GGUF sha256 `61b7930589b7…` |
| K-53 `veri_50` | GGUF sha256 `6c4ba5bb1011…` |
| K-53 `yalniz_duzeltme` | GGUF sha256 `24a48da7c447…` |
| K-53 `yalniz_uretim` | GGUF sha256 `0d67a29f4607…` |

İki oturumda dönüştürülen modellerin (ör. `bozmasiz`, `yalniz_duzeltme`) özetleri iki oturumda aynıdır. `tam_r8` ölçümü tamamlanmadığı için raporlanmadı.

## Ek B. Test kurallarının tam metinleri

Ana deneyde kullanılan 17 SigmaHQ kuralı (13.11.2026 metinleri). "Özet", YAML metninin SHA-256 değerinin ilk 16 hanesidir; "commit ile aynı",
tespit bloğunun eğitim kurallarının alındığı SigmaHQ commit'iyle aynı olup olmadığını gösterir.

**Tablo B.1. Test kuralları**

| Kural | Sigma kimliği | Son değişiklik | Özet | Commit ile aynı |
|---|---|---|---|---|
| `net_user_add` | `cd219ff3-fa99-45d4-8380-a7d15116c6dc` | 2023-02-21 | `577d73782b481749` | evet |
| `regedit_import_keys` | `73bba97f-a82d-42ce-b315-9182e76c57b1` | 2024-03-13 | `de2d7e8c7319ae17` | evet |
| `schtasks_creation` | `92626ddd-662c-49e3-ac59-f6535f12d189` | 2025-10-22 | `6faa68a03960875c` | evet |
| `sc_stop_service` | `81bcb81b-5b1f-474b-b373-52c871aaa7b1` | 2024-01-18 | `119c07422f5a7ce5` | evet |
| `powershell_encode` | `fb843269-508c-4b76-8b8d-88679db22ce7` | 2023-01-05 | `c97bb2495a532775` | evet |
| `powershell_base64_invoke` | `6385697e-9f1b-40bd-8817-f4a91f40508e` | 2023-04-06 | `b8a14b33e8c404ab` | evet |
| `powershell_set_policies_to_unsecure_level` | `87e3c4e8-a6a8-4ad9-bb4f-46e7ff99a180` | 2025-10-07 | `ef984ac6d7a76499` | evet |
| `sysinternals_sysmon_config_update` | `87911521-7098-470b-a459-9a57fc80bdfd` | 2026-06-29 | `2036312f99a11de3` | evet |
| `susp_local_system_owner_account_discovery` | `502b42de-4306-40b4-9596-6f590c81f073` | 2025-10-20 | `b697d26024419640` | evet |
| `powershell_download_iex` | `85b0b087-eddf-4a2b-b033-d771fa2b9775` | 2025-07-18 | `8ba76de2f23ec4c1` | evet |
| `cmd_del_execution` | `379fa130-190e-4c3f-b7bc-6c8e834485f3` | 2024-03-05 | `e4ec32bad06e9e7c` | evet |
| `sc_create_service` | `85ff530b-261d-48c6-a441-facaa2e81e48` | 2025-09-01 | `2d0a0fbc835f177b` | evet |
| `certutil_download` | `19b08b1c-861d-4e75-a1ef-ea0c1baf202b` | 2025-12-01 | `1262c65c22592b28` | evet |
| `bitsadmin_download` | `d059842b-6b9d-4ed1-b5c3-5b89143c6ede` | 2023-02-15 | `26747eb1e298fb92` | evet |
| `csc_susp_dynamic_compilation` | `dcaa3f04-70c3-427a-80b4-b870d73c94c4` | 2026-03-23 | `1387bb4c83061260` | evet |
| `hostname_execution` | `7be5fb68-f9ef-476d-8b51-0256ebece19e` | 2022-01-01 | `68a20aca7def5223` | evet |
| `reg_dumping_sensitive_hives` | `fd877b94-9bb5-4191-bb25-d79cbd93c167` | 2023-12-13 | `ba93ca6e6c001483` | HAYIR |

`reg_dumping_sensitive_hives` depoda 13.11.2026'da güncellendi; ölçümler kullanılan (eski) sürümle yapıldı.

### B.1 `net_user_add`

```yaml
title: New User Created Via Net.EXE
id: cd219ff3-fa99-45d4-8380-a7d15116c6dc
related:
- id: b9f0e6f5-09b4-4358-bae4-08408705bd5c
  type: similar
status: test
description: Identifies the creation of local users via the net.exe command.
references:
- https://eqllib.readthedocs.io/en/latest/analytics/014c3f51-89c6-40f1-ac9c-5688f26090ab.html
- https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1136.001/T1136.001.md
author: Endgame, JHasenbusch (adapted to Sigma for oscd.community)
date: 2018-10-30
modified: 2023-02-21
tags:
- attack.persistence
- attack.t1136.001
logsource:
  category: process_creation
  product: windows
detection:
  selection_img:
  - Image|endswith:
    - \net.exe
    - \net1.exe
  - OriginalFileName:
    - net.exe
    - net1.exe
  selection_cli:
    CommandLine|contains|all:
    - user
    - add
  condition: all of selection_*
falsepositives:
- Legitimate user creation.
- Better use event IDs for user creation rather than command line rules.
level: medium
```

### B.2 `regedit_import_keys`

```yaml
title: Imports Registry Key From a File
id: 73bba97f-a82d-42ce-b315-9182e76c57b1
related:
- id: 0b80ade5-6997-4b1d-99a1-71701778ea61
  type: similar
status: test
description: Detects the import of the specified file to the registry with regedit.exe.
references:
- https://lolbas-project.github.io/lolbas/Binaries/Regedit/
- https://gist.github.com/api0cradle/cdd2d0d0ec9abb686f0e89306e277b8f
author: Oddvar Moe, Sander Wiebing, oscd.community
date: 2020-10-07
modified: 2024-03-13
tags:
- attack.persistence
- attack.defense-impairment
- attack.t1112
logsource:
  category: process_creation
  product: windows
detection:
  selection_img:
  - Image|endswith: \regedit.exe
  - OriginalFileName: REGEDIT.EXE
  selection_cli:
    CommandLine|contains:
    - ' /i '
    - ' /s '
    - .reg
  filter_1:
    CommandLine|contains|windash:
    - ' -e '
    - ' -a '
    - ' -c '
  filter_2:
    CommandLine|re: :[^ \\]
  condition: all of selection_* and not all of filter_*
falsepositives:
- Legitimate import of keys
- Evernote
level: medium
```

### B.3 `schtasks_creation`

```yaml
title: Scheduled Task Creation Via Schtasks.EXE
id: 92626ddd-662c-49e3-ac59-f6535f12d189
status: test
description: Detects the creation of scheduled tasks by user accounts via the "schtasks" utility.
references:
- https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/schtasks-create
author: Florian Roth (Nextron Systems)
date: 2019-01-16
modified: 2025-10-22
tags:
- attack.execution
- attack.persistence
- attack.privilege-escalation
- attack.t1053.005
- attack.s0111
- car.2013-08-001
- stp.1u
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    Image|endswith: \schtasks.exe
    CommandLine|contains: ' /create '
  filter_main_system_user:
    User|contains:
    - AUTHORI
    - AUTORI
  filter_optional_msoffice:
    ParentImage:
    - C:\Program Files\Microsoft Office\root\integration\integrator.exe
    - C:\Program Files (x86)\Microsoft Office\root\integration\integrator.exe
    Image:
    - C:\Windows\System32\schtasks.exe
    - C:\Windows\SysWOW64\schtasks.exe
    CommandLine|contains: Microsoft\Office\Office Performance Monitor
  condition: selection and not 1 of filter_main_* and not 1 of filter_optional_*
falsepositives:
- Administrative activity
- Software installation
level: low
```

### B.4 `sc_stop_service`

```yaml
title: Stop Windows Service Via Sc.EXE
id: 81bcb81b-5b1f-474b-b373-52c871aaa7b1
related:
- id: eb87818d-db5d-49cc-a987-d5da331fbd90
  type: obsolete
status: test
description: Detects the stopping of a Windows service via the "sc.exe" utility
references:
- https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc742107(v=ws.11)
author: Jakob Weinzettl, oscd.community, Nasreddine Bencherchali (Nextron Systems)
date: 2023-03-05
modified: 2024-01-18
tags:
- attack.impact
- attack.t1489
logsource:
  category: process_creation
  product: windows
detection:
  selection_img:
  - OriginalFileName: sc.exe
  - Image|endswith: \sc.exe
  selection_cli:
    CommandLine|contains: ' stop '
  condition: all of selection_*
falsepositives:
- There are many legitimate reasons to stop a service. This rule isn't looking for any suspicious behavior in particular. Filter legitimate activity accordingly
level: low
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_sc_stop_service/info.yml
```

### B.5 `powershell_encode`

```yaml
title: Suspicious Execution of Powershell with Base64
id: fb843269-508c-4b76-8b8d-88679db22ce7
status: test
description: Commandline to launch powershell with a base64 payload
references:
- https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1059.001/T1059.001.md#atomic-test-20---powershell-invoke-known-malicious-cmdlets
- https://unit42.paloaltonetworks.com/unit42-pulling-back-the-curtains-on-encodedcommand-powershell-attacks/
- https://mikefrobbins.com/2017/06/15/simple-obfuscation-with-powershell-using-base64-encoding/
author: frack113
date: 2022-01-02
modified: 2023-01-05
tags:
- attack.execution
- attack.t1059.001
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    Image|endswith:
    - \powershell.exe
    - \pwsh.exe
    CommandLine|contains:
    - ' -e '
    - ' -en '
    - ' -enc '
    - ' -enco'
    - ' -ec '
  filter_encoding:
    CommandLine|contains: ' -Encoding '
  filter_azure:
    ParentImage|contains:
    - C:\Packages\Plugins\Microsoft.GuestConfiguration.ConfigurationforWindows\
    - \gc_worker.exe
  condition: selection and not 1 of filter_*
falsepositives:
- Unknown
level: medium
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_powershell_encode/info.yml
```

### B.6 `powershell_base64_invoke`

```yaml
title: PowerShell Base64 Encoded Invoke Keyword
id: 6385697e-9f1b-40bd-8817-f4a91f40508e
related:
- id: fd6e2919-3936-40c9-99db-0aa922c356f7
  type: obsolete
status: test
description: Detects UTF-8 and UTF-16 Base64 encoded powershell 'Invoke-' calls
references:
- https://thedfirreport.com/2022/05/09/seo-poisoning-a-gootloader-story/
author: pH-T (Nextron Systems), Harjot Singh, @cyb3rjy0t
date: 2022-05-20
modified: 2023-04-06
tags:
- attack.execution
- attack.stealth
- attack.t1059.001
- attack.t1027
logsource:
  category: process_creation
  product: windows
detection:
  selection_img:
  - Image|endswith:
    - \powershell.exe
    - \pwsh.exe
  - OriginalFileName:
    - PowerShell.EXE
    - pwsh.dll
  selection_cli_enc:
    CommandLine|contains: ' -e'
  selection_cli_invoke:
    CommandLine|contains:
    - SQBuAHYAbwBrAGUALQ
    - kAbgB2AG8AawBlAC0A
    - JAG4AdgBvAGsAZQAtA
    - SW52b2tlL
    - ludm9rZS
    - JbnZva2Ut
  condition: all of selection_*
falsepositives:
- Unknown
level: high
simulation:
- type: atomic red team
  name: Create a Process using WMI Query and an Encoded Command
  technique: T1047
  atomic_guid: 7db7a7f9-9531-4840-9b30-46220135441c
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_powershell_base64_invoke/info.yml
```

### B.7 `powershell_set_policies_to_unsecure_level`

```yaml
title: Change PowerShell Policies to an Insecure Level
id: 87e3c4e8-a6a8-4ad9-bb4f-46e7ff99a180
related:
- id: cf2e938e-9a3e-4fe8-a347-411642b28a9f
  type: similar
- id: 61d0475c-173f-4844-86f7-f3eebae1c66b
  type: similar
- id: fad91067-08c5-4d1a-8d8c-d96a21b37814
  type: similar
status: test
description: Detects changing the PowerShell script execution policy to a potentially insecure level using the "-ExecutionPolicy" flag.
references:
- https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/set-executionpolicy?view=powershell-7.4
- https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies?view=powershell-7.4
- https://adsecurity.org/?p=2604
- https://thedfirreport.com/2021/11/01/from-zero-to-domain-admin/
author: frack113
date: 2021-11-01
modified: 2025-10-07
tags:
- attack.execution
- attack.t1059.001
logsource:
  product: windows
  category: process_creation
detection:
  selection_img:
  - OriginalFileName:
    - powershell_ise.exe
    - PowerShell.EXE
    - pwsh.dll
  - Image|endswith:
    - \powershell_ise.exe
    - \powershell.exe
    - \pwsh.exe
  selection_option:
    CommandLine|contains:
    - '-executionpolicy '
    - ' -ep '
    - ' -exec '
  selection_level:
    CommandLine|contains:
    - Bypass
    - Unrestricted
  filter_main_powershell_core:
    ParentImage:
    - C:\Windows\SysWOW64\msiexec.exe
    - C:\Windows\System32\msiexec.exe
    CommandLine|contains:
    - -NoProfile -ExecutionPolicy Bypass -File "C:\Program Files\PowerShell\7\
    - -NoProfile -ExecutionPolicy Bypass -File "C:\Program Files (x86)\PowerShell\7\
  filter_optional_avast:
    ParentImage|contains:
    - C:\Program Files\Avast Software\Avast\
    - C:\Program Files (x86)\Avast Software\Avast\
    - \instup.exe
    CommandLine|contains:
    - -ExecutionPolicy ByPass -File "C:\Program Files\Avast Software\Avast
    - -ExecutionPolicy ByPass -File "C:\Program Files (x86)\Avast Software\Avast\
  condition: all of selection_* and not 1 of filter_main_* and not 1 of filter_optional_*
falsepositives:
- Administrator scripts
level: medium
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_powershell_set_policies_to_unsecure_level/info.yml
```

### B.8 `sysinternals_sysmon_config_update`

```yaml
title: Sysmon Configuration Update
id: 87911521-7098-470b-a459-9a57fc80bdfd
status: test
description: Detects updates to Sysmon's configuration. Attackers might update or replace the Sysmon configuration with a bare bone one to avoid monitoring without shutting down the service completely
references:
- https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon
author: Nasreddine Bencherchali (Nextron Systems)
date: 2023-03-09
modified: 2026-06-29
tags:
- attack.defense-impairment
- attack.t1685
logsource:
  category: process_creation
  product: windows
detection:
  selection_pe:
  - Image|endswith:
    - \Sysmon64.exe
    - \Sysmon64a.exe
    - \Sysmon.exe
  - Description: System activity monitor
  selection_cli:
    CommandLine|contains|windash: -c
  condition: all of selection_*
falsepositives:
- Legitimate administrators might use this command to update Sysmon configuration.
level: medium
```

### B.9 `susp_local_system_owner_account_discovery`

```yaml
title: Local Accounts Discovery
id: 502b42de-4306-40b4-9596-6f590c81f073
status: test
related:
- id: e28a5a99-da44-436d-b7a0-2afc20a5f413
  type: obsolete
description: Local accounts, System Owner/User discovery using operating systems utilities
references:
- https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1033/T1033.md
author: Timur Zinniatullin, Daniil Yugoslavskiy, oscd.community
date: 2019-10-21
modified: 2025-10-20
tags:
- attack.discovery
- attack.t1033
- attack.t1087.001
logsource:
  category: process_creation
  product: windows
detection:
  selection_other_img:
  - Image|endswith:
    - \whoami.exe
    - \quser.exe
    - \qwinsta.exe
  - OriginalFileName:
    - whoami.exe
    - quser.exe
    - qwinsta.exe
  selection_other_wmi:
    Image|endswith: \wmic.exe
    CommandLine|contains|all:
    - useraccount
    - get
  selection_other_cmdkey:
    Image|endswith: \cmdkey.exe
    CommandLine|contains: ' /l'
  selection_cmd:
    Image|endswith: \cmd.exe
    CommandLine|contains|all:
    - ' /c'
    - 'dir '
    - \Users\
  filter_cmd:
    CommandLine|contains: ' rmdir '
  selection_net:
    Image|endswith:
    - \net.exe
    - \net1.exe
    CommandLine|contains: user
  filter_net:
    CommandLine|contains:
    - /domain
    - /add
    - /delete
    - /active
    - /expires
    - /passwordreq
    - /scriptpath
    - /times
    - /workstations
  condition: (selection_cmd and not filter_cmd) or (selection_net and not filter_net) or 1 of selection_other_*
falsepositives:
- Legitimate administrator or user enumerates local users for legitimate reason
level: low
simulation:
- type: atomic-red-team
  name: WMI Reconnaissance Users
  technique: T1047
  atomic_guid: c107778c-dcf5-47c5-af2e-1d058a3df3ea
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_susp_local_system_owner_account_discovery/info.yml
```

### B.10 `powershell_download_iex`

```yaml
title: PowerShell Download and Execution Cradles
id: 85b0b087-eddf-4a2b-b033-d771fa2b9775
status: test
description: Detects PowerShell download and execution cradles.
references:
- https://github.com/VirtualAlllocEx/Payload-Download-Cradles/blob/88e8eca34464a547c90d9140d70e9866dcbc6a12/Download-Cradles.cmd
- https://labs.withsecure.com/publications/fin7-target-veeam-servers
author: Florian Roth (Nextron Systems)
date: 2022-03-24
modified: 2025-07-18
tags:
- attack.execution
- attack.t1059
logsource:
  product: windows
  category: process_creation
detection:
  selection_download:
    CommandLine|contains:
    - .DownloadString(
    - .DownloadFile(
    - 'Invoke-WebRequest '
    - 'iwr '
    - 'Invoke-RestMethod '
    - 'irm '
  selection_iex:
    CommandLine|contains:
    - ;iex $
    - '| IEX'
    - '|IEX '
    - I`E`X
    - I`EX
    - IE`X
    - 'iex '
    - IEX (
    - IEX(
    - Invoke-Expression
  condition: all of selection_*
falsepositives:
- Some PowerShell installers were seen using similar combinations. Apply filters accordingly
level: high
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_powershell_download_iex/info.yml
```

### B.11 `cmd_del_execution`

```yaml
title: File Deletion Via Del
id: 379fa130-190e-4c3f-b7bc-6c8e834485f3
status: test
description: 'Detects execution of the builtin "del"/"erase" commands in order to delete files.

  Adversaries may delete files left behind by the actions of their intrusion activity.

  Malware, tools, or other non-native files dropped or created on a system by an adversary may leave traces to indicate to what was done within a network and how.

  Removal of these files can occur during an intrusion, or as part of a post-intrusion process to minimize the adversary''s footprint.

  '
references:
- https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1070.004/T1070.004.md
- https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/erase
author: frack113
date: 2022-01-15
modified: 2024-03-05
tags:
- attack.stealth
- attack.t1070.004
logsource:
  category: process_creation
  product: windows
detection:
  selection_img:
  - Image|endswith: \cmd.exe
  - OriginalFileName: Cmd.Exe
  selection_del:
    CommandLine|contains:
    - 'del '
    - 'erase '
  selection_flags:
    CommandLine|contains|windash:
    - ' -f'
    - ' -s'
    - ' -q'
  condition: all of selection_*
falsepositives:
- False positives levels will differ Depending on the environment. You can use a combination of ParentImage and other keywords from the CommandLine field to filter legitimate activity
level: low
```

### B.12 `sc_create_service`

```yaml
title: New Service Creation Using Sc.EXE
id: 85ff530b-261d-48c6-a441-facaa2e81e48
related:
- id: c02e96b7-c63a-4c47-bd83-4a9f74afcfb2
  type: similar
status: test
description: Detects the creation of a new service using the "sc.exe" utility.
references:
- https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1543.003/T1543.003.md
author: Timur Zinniatullin, Daniil Yugoslavskiy, oscd.community
date: 2023-02-20
modified: 2025-09-01
tags:
- attack.persistence
- attack.privilege-escalation
- attack.t1543.003
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    Image|endswith: \sc.exe
    CommandLine|contains|all:
    - create
    - binPath
  filter_optional_dropbox:
    ParentImage|startswith:
    - C:\Program Files (x86)\Dropbox\Client\
    - C:\Program Files\Dropbox\Client\
    ParentImage|endswith: \Dropbox.exe
  condition: selection and not 1 of filter_optional_*
falsepositives:
- Legitimate administrator or user creates a service for legitimate reasons.
- Software installation
level: low
```

### B.13 `certutil_download`

```yaml
title: Suspicious Download Via Certutil.EXE
id: 19b08b1c-861d-4e75-a1ef-ea0c1baf202b
related:
    - id: 13e6fe51-d478-4c7e-b0f2-6da9b400a829
      type: similar
status: test
description: Detects the execution of certutil with certain flags that allow the utility to download files.
references:
    - https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/certutil
    - https://forensicitguy.github.io/agenttesla-vba-certutil-download/
    - https://news.sophos.com/en-us/2021/04/13/compromised-exchange-server-hosting-cryptojacker-targeting-other-exchange-servers/
    - https://twitter.com/egre55/status/1087685529016193025
    - https://lolbas-project.github.io/lolbas/Binaries/Certutil/
    - https://www.hexacorn.com/blog/2020/08/23/certutil-one-more-gui-lolbin
author: Florian Roth (Nextron Systems), Jonhnathan Ribeiro, oscd.community, Nasreddine Bencherchali (Nextron Systems)
date: 2023-02-15
modified: 2025-12-01
tags:
    - attack.stealth
    - attack.t1027
    - attack.command-and-control
    - attack.t1105
logsource:
    category: process_creation
    product: windows
detection:
    selection_img:
        - Image|endswith: '\certutil.exe'
        - OriginalFileName: 'CertUtil.exe'
    selection_flags:
        CommandLine|contains:
            - 'urlcache '
            - 'verifyctl '
            - 'URL '
    selection_http:
        CommandLine|contains: 'http'
    condition: all of selection_*
falsepositives:
    - Unknown
level: medium
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_certutil_download/info.yml
```

### B.14 `bitsadmin_download`

```yaml
title: File Download Via Bitsadmin
id: d059842b-6b9d-4ed1-b5c3-5b89143c6ede
status: test
description: Detects usage of bitsadmin downloading a file
references:
    - https://blog.netspi.com/15-ways-to-download-a-file/#bitsadmin
    - https://isc.sans.edu/diary/22264
    - https://lolbas-project.github.io/lolbas/Binaries/Bitsadmin/
author: Michael Haag, FPT.EagleEye
date: 2017-03-09
modified: 2023-02-15
tags:
    - attack.persistence
    - attack.execution
    - attack.stealth
    - attack.t1197
    - attack.s0190
    - attack.t1036.003
    - attack.command-and-control
    - attack.t1105
logsource:
    category: process_creation
    product: windows
detection:
    selection_img:
        - Image|endswith: '\bitsadmin.exe'
        - OriginalFileName: 'bitsadmin.exe'
    selection_cmd:
        CommandLine|contains: ' /transfer '
    selection_cli_1:
        CommandLine|contains:
            - ' /create '
            - ' /addfile '
    selection_cli_2:
        CommandLine|contains: 'http'
    condition: selection_img and (selection_cmd or all of selection_cli_*)
falsepositives:
    - Some legitimate apps use this, but limited.
level: medium
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_bitsadmin_download/info.yml
simulation:
    - type: atomic-red-team
      name: Windows - BITSAdmin BITS Download
      technique: T1105
      atomic_guid: a1921cd3-9a2d-47d5-a891-f1d0f2a7a31b
```

### B.15 `csc_susp_dynamic_compilation`

```yaml
title: Dynamic .NET Compilation Via Csc.EXE
id: dcaa3f04-70c3-427a-80b4-b870d73c94c4
status: test
description: Detects execution of "csc.exe" to compile .NET code. Attackers often leverage this to compile code on the fly and use it in other stages.
references:
- https://securityboulevard.com/2019/08/agent-tesla-evading-edr-by-removing-api-hooks/
- https://www.clearskysec.com/wp-content/uploads/2018/11/MuddyWater-Operations-in-Lebanon-and-Oman.pdf
- https://app.any.run/tasks/c6993447-d1d8-414e-b856-675325e5aa09/
- https://twitter.com/gN3mes1s/status/1206874118282448897
- https://github.com/redcanaryco/atomic-red-team/blob/b27a3cb25025161d49ac861cb216db68c46a3537/atomics/T1027.004/T1027.004.md#atomic-test-1---compile-after-delivery-using-cscexe
author: Florian Roth (Nextron Systems), X__Junior (Nextron Systems)
date: 2019-08-24
modified: 2026-03-23
tags:
- attack.stealth
- attack.t1027.004
logsource:
  category: process_creation
  product: windows
detection:
  selection_img:
    Image|endswith: \csc.exe
  selection_susp_location_1:
    CommandLine|contains:
    - :\Perflogs\
    - :\Users\Public\
    - \AppData\Local\Temp\
    - \Temporary Internet
    - \Windows\Temp\
  selection_susp_location_2:
  - CommandLine|contains|all:
    - :\Users\
    - \Favorites\
  - CommandLine|contains|all:
    - :\Users\
    - \Favourites\
  - CommandLine|contains|all:
    - :\Users\
    - \Contacts\
  - CommandLine|contains|all:
    - :\Users\
    - \Pictures\
  selection_susp_location_3:
    CommandLine|re: (?:[Pp]rogram[Dd]ata|%(?:[Ll]ocal)?[Aa]pp[Dd]ata%|\\[Aa]pp[Dd]ata\\(?:[Ll]ocal(?:[Ll]ow)?|[Rr]oaming))\\[^\\]{1,256}$
  filter_main_programfiles:
    ParentImage|startswith:
    - C:\Program Files (x86)\
    - C:\Program Files\
  filter_main_sdiagnhost:
    ParentImage: C:\Windows\System32\sdiagnhost.exe
  filter_main_w3p:
    ParentImage: C:\Windows\System32\inetsrv\w3wp.exe
  filter_optional_chocolatey:
    ParentImage:
    - C:\ProgramData\chocolatey\choco.exe
    - C:\ProgramData\chocolatey\tools\shimgen.exe
  filter_optional_defender:
    ParentCommandLine|contains: \ProgramData\Microsoft\Windows Defender Advanced Threat Protection
  filter_optional_ansible:
    ParentCommandLine|contains:
    - JwB7ACIAZgBhAGkAbABlAGQAIgA6AHQAcgB1AGUALAAiAG0AcwBnACIAOgAiAEEAbgBzAGkAYgBsAGUAIAByAGUAcQB1AGkAcgBlAHMAIABQAG8AdwBlAHIAUwBoAGUAbABsACAAdgAzAC4AMAAgAG8AcgAgAG4AZQB3AGUAcgAiAH0AJw
    - cAewAiAGYAYQBpAGwAZQBkACIAOgB0AHIAdQBlACwAIgBtAHMAZwAiADoAIgBBAG4AcwBpAGIAbABlACAAcgBlAHEAdQBpAHIAZQBzACAAUABvAHcAZQByAFMAaABlAGwAbAAgAHYAMwAuADAAIABvAHIAIABuAGUAdwBlAHIAIgB9ACcA
    - nAHsAIgBmAGEAaQBsAGUAZAAiADoAdAByAHUAZQAsACIAbQBzAGcAIgA6ACIAQQBuAHMAaQBiAGwAZQAgAHIAZQBxAHUAaQByAGUAcwAgAFAAbwB3AGUAcgBTAGgAZQBsAGwAIAB2ADMALgAwACAAbwByACAAbgBlAHcAZQByACIAfQAnA
  condition: selection_img and 1 of selection_susp_location_* and not 1 of filter_main_* and not 1 of filter_optional_*
falsepositives:
- Legitimate software from program files - https://twitter.com/gN3mes1s/status/1206874118282448897
- Legitimate Microsoft software - https://twitter.com/gabriele_pippi/status/1206907900268072962
- Ansible
level: medium
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_csc_susp_dynamic_compilation/info.yml
```

### B.16 `hostname_execution`

```yaml
title: Suspicious Execution of Hostname
id: 7be5fb68-f9ef-476d-8b51-0256ebece19e
status: test
description: Use of hostname to get information
references:
    - https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1082/T1082.md#atomic-test-6---hostname-discovery-windows
    - https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/hostname
author: frack113
date: 2022-01-01
tags:
    - attack.discovery
    - attack.t1082
logsource:
    category: process_creation
    product: windows
detection:
    selection:
        Image|endswith: '\HOSTNAME.EXE'
    condition: selection
falsepositives:
    - Unknown
level: low
```

### B.17 `reg_dumping_sensitive_hives`

```yaml
title: Dumping of Sensitive Hives Via Reg.EXE
id: fd877b94-9bb5-4191-bb25-d79cbd93c167
related:
    - id: 038cd51c-3ad8-41c5-ba8f-5d1c92f3cc1e
      type: obsolete
    - id: 4d6c9da1-318b-4edf-bcea-b6c93fa98fd0
      type: obsolete
status: test
description: Detects the usage of "reg.exe" in order to dump sensitive registry hives. This includes SAM, SYSTEM and SECURITY hives.
references:
    - https://www.slideshare.net/heirhabarov/hunting-for-credentials-dumping-in-windows-environment
    - https://eqllib.readthedocs.io/en/latest/analytics/aed95fc6-5e3f-49dc-8b35-06508613f979.html
    - https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1003/T1003.md
    - https://www.wietzebeukema.nl/blog/windows-command-line-obfuscation
    - https://github.com/redcanaryco/atomic-red-team/blob/f339e7da7d05f6057fdfcdd3742bfcf365fee2a9/atomics/T1003.002/T1003.002.md#atomic-test-1---registry-dump-of-sam-creds-and-secrets
author: Teymur Kheirkhabarov, Endgame, JHasenbusch, Daniil Yugoslavskiy, oscd.community, frack113
date: 2019-10-22
modified: 2023-12-13
tags:
    - attack.credential-access
    - attack.t1003.002
    - attack.t1003.004
    - attack.t1003.005
    - car.2013-07-001
logsource:
    category: process_creation
    product: windows
detection:
    selection_img:
        - Image|endswith: '\reg.exe'
        - OriginalFileName: 'reg.exe'
    selection_cli_flag:
        CommandLine|contains:
            - ' save '
            - ' export '
            - ' ˢave '
            - ' eˣport '
    selection_cli_hklm:
        CommandLine|contains:
            - 'hklm'
            - 'hk˪m'
            - 'hkey_local_machine'
            - 'hkey_˪ocal_machine'
            - 'hkey_loca˪_machine'
            - 'hkey_˪oca˪_machine'
    selection_cli_hive:
        CommandLine|contains:
            - '\system'
            - '\sam'
            - '\security'
            - '\ˢystem'
            - '\syˢtem'
            - '\ˢyˢtem'
            - '\ˢam'
            - '\ˢecurity'
    condition: all of selection_*
falsepositives:
    - Dumping hives for legitimate purpouse i.e. backup or forensic investigation
level: high
regression_tests_path: regression_data/rules/windows/process_creation/proc_creation_win_reg_dumping_sensitive_hives/info.yml
```

## Ek C. Mikro-F1

Mikro-F1, bir grubun bütün denemelerindeki TP, FP ve FN toplamlarından hesaplanır; olayı çok olan kurallar (ör. 89 hedefli
`csc_susp_dynamic_compilation`) sonucu baskılar. Bu yüzden birincil ölçüt makro-F1'dir (Bölüm 3.6). Ölçüt A ve B tanımları makro-F1'deki gibidir.

**Tablo C.1. 1. grup, 3a ve üretim: makro-F1 ve mikro-F1 (A ve B)**

| Model | Grup / koşul | Geçerli | Makro A | Makro B | Mikro A | Mikro B |
|---|---|---:|---:|---:|---:|---:|
| Llama | 1. grup / amac | 73/135 | 0,234 | 0,145 | 0,205 | 0,209 |
| Llama | 1. grup / geri bildirim | 69/135 | 0,254 | 0,131 | 0,258 | 0,192 |
| Llama | 3a / amac | 6/18 | 0,865 | 0,266 | 0,854 | 0,396 |
| Llama | 3a / geri bildirim | 12/18 | 0,506 | 0,201 | 0,169 | 0,142 |
| Llama | üretim / aciklama | 32/51 | 0,184 | 0,184 | 0,153 | 0,153 |
| Llama | üretim / ornekli | 21/51 | 0,196 | 0,196 | 0,171 | 0,171 |
| Llama | üretim / dongu | 40/51 | 0,313 | 0,313 | 0,201 | 0,201 |
| Phi | 1. grup / amac | 35/135 | 0,210 | 0,044 | 0,243 | 0,094 |
| Phi | 1. grup / geri bildirim | 31/135 | 0,240 | 0,065 | 0,217 | 0,171 |
| Phi | 3a / amac | 5/18 | 0,763 | 0,102 | 0,720 | 0,370 |
| Phi | 3a / geri bildirim | 0/18 | 0,906 | 0,000 | 0,860 | 0,000 |
| Phi | üretim / aciklama | 0/51 | 0,000 | 0,000 | 0,000 | 0,000 |
| Phi | üretim / ornekli | 0/51 | 0,000 | 0,000 | 0,000 | 0,000 |
| Phi | üretim / dongu | 0/51 | 0,000 | 0,000 | 0,000 | 0,000 |
| Gemma | 1. grup / amac | 49/135 | 0,254 | 0,083 | 0,290 | 0,121 |
| Gemma | 1. grup / geri bildirim | 5/135 | 0,232 | 0,004 | 0,273 | 0,020 |
| Gemma | 3a / amac | 6/18 | 0,906 | 0,319 | 0,860 | 0,214 |
| Gemma | 3a / geri bildirim | 0/18 | 0,906 | 0,000 | 0,860 | 0,000 |
| Gemma | üretim / aciklama | 0/51 | 0,000 | 0,000 | 0,000 | 0,000 |
| Gemma | üretim / ornekli | 0/51 | 0,000 | 0,000 | 0,000 | 0,000 |
| Gemma | üretim / dongu | 0/51 | 0,000 | 0,000 | 0,000 | 0,000 |
| Phi-LoRA | 1. grup / amac | 134/135 | 0,366 | 0,365 | 0,378 | 0,377 |
| Phi-LoRA | 1. grup / geri bildirim | 132/135 | 0,414 | 0,411 | 0,334 | 0,357 |
| Phi-LoRA | 3a / amac | 18/18 | 0,789 | 0,789 | 0,845 | 0,845 |
| Phi-LoRA | 3a / geri bildirim | 17/18 | 0,644 | 0,589 | 0,449 | 0,427 |
| Phi-LoRA | üretim / aciklama | 11/51 | 0,031 | 0,031 | 0,021 | 0,021 |
| Phi-LoRA | üretim / ornekli | 46/51 | 0,399 | 0,399 | 0,470 | 0,470 |
| Phi-LoRA | üretim / dongu | 51/51 | 0,516 | 0,516 | 0,616 | 0,616 |
| Llama-LoRA | 1. grup / amac | 135/135 | 0,670 | 0,670 | 0,480 | 0,480 |
| Llama-LoRA | 1. grup / geri bildirim | 135/135 | 0,708 | 0,708 | 0,475 | 0,475 |
| Llama-LoRA | 3a / amac | 18/18 | 0,779 | 0,779 | 0,720 | 0,720 |
| Llama-LoRA | 3a / geri bildirim | 18/18 | 0,781 | 0,781 | 0,852 | 0,852 |
| Llama-LoRA | üretim / aciklama | 51/51 | 0,340 | 0,340 | 0,145 | 0,145 |
| Llama-LoRA | üretim / ornekli | 51/51 | 0,528 | 0,528 | 0,568 | 0,568 |
| Llama-LoRA | üretim / dongu | 51/51 | 0,470 | 0,470 | 0,524 | 0,524 |

**Tablo C.2. 2. grup: makro-F1 ve mikro-F1 (A)**

| Model | Koşul | Geçerli | Makro A | Mikro A |
|---|---|---:|---:|---:|
| Llama | amac | 130/246 | 0,239 | 0,155 |
| Llama | geri bildirim | 135/246 | 0,228 | 0,175 |
| Phi | amac | 72/246 | 0,184 | 0,115 |
| Phi | geri bildirim | 66/246 | 0,193 | 0,125 |
| Gemma | amac | 117/246 | 0,193 | 0,139 |
| Gemma | geri bildirim | 26/246 | 0,206 | 0,142 |
| Llama-LoRA | amac | 246/246 | 0,232 | 0,161 |
| Llama-LoRA | geri bildirim | 246/246 | 0,259 | 0,193 |
| Phi-LoRA | amac | 245/246 | 0,202 | 0,164 |
| Phi-LoRA | geri bildirim | 243/246 | 0,220 | 0,162 |

Kaynak: `istatistik_K44.txt` (D-8) ve `istatistik_grup2_3b.txt` (D-16). 1. grup, 3a ve üretim yerel ölçümdür.

## Ek D. Ek test aileleri (K-44)

Bölüm 7.2'deki LoRA − taban ailesi dışındaki K-44 aileleri: (a) taban modellerde koşul, (b) taban modeller arası, (d) LoRA modellerinde
koşul; birincil ölçüt A, her aile kendi içinde Holm ile düzeltilmiştir. Satır biçimi: karşılaştırma, kural sayısı, ortalamalar, fark
ve %95 bootstrap GA, sıfır olmayan fark sayısı, r, kesin Wilcoxon p, işaret testi p ve Holm p. Ana iddialar bu ailelere dayanmaz.

**D.1. 1. grup, 3a ve üretim (`istatistik_K44.txt`)**

```text
-- a) Taban modeller: kosul (12 test)
  Llama: kontrollu_bozma geri_bildirim - amac          n=12 (0 olmayan 11) 0.234->0.254 fark=+0.020 [-0.020; +0.066] r=+0.12 pW=0.7646 pIsaret=0.3984 Holm=1.0000 HolmTum=1.0000
  Llama: gercek_hata geri_bildirim - amac              n= 6 (0 olmayan  5) 0.865->0.506 fark=-0.358 [-0.678; -0.080] r=-0.73 pW=0.1875 pIsaret=0.1875 Holm=1.0000 HolmTum=1.0000
  Llama: uretim ornekli - aciklama                     n=16 (0 olmayan 13) 0.184->0.196 fark=+0.012 [-0.114; +0.160] r=-0.16 pW=0.6355 pIsaret=0.8691 Holm=1.0000 HolmTum=1.0000
  Llama: uretim dongu - ornekli                        n=16 (0 olmayan 13) 0.196->0.313 fark=+0.117 [-0.018; +0.217] r=+0.71 pW=0.0212 pIsaret=0.0774 Holm=0.2336 HolmTum=0.7009
  Phi: kontrollu_bozma geri_bildirim - amac            n=12 (0 olmayan  8) 0.210->0.240 fark=+0.030 [+0.012; +0.053] r=+1.00 pW=0.0078 pIsaret=0.0078 Holm=0.0938 HolmTum=0.2969
  Phi: gercek_hata geri_bildirim - amac                n= 6 (0 olmayan  3) 0.763->0.906 fark=+0.143 [+0.042; +0.254] r=+1.00 pW=0.2500 pIsaret=0.2500 Holm=1.0000 HolmTum=1.0000
  Phi: uretim ornekli - aciklama                       n=16 (0 olmayan  0) 0.000->0.000 fark=+0.000 [+0.000; +0.000] r=+0.00 pW=1.0000 pIsaret=1.0000 Holm=1.0000 HolmTum=1.0000
  Phi: uretim dongu - ornekli                          n=16 (0 olmayan  0) 0.000->0.000 fark=+0.000 [+0.000; +0.000] r=+0.00 pW=1.0000 pIsaret=1.0000 Holm=1.0000 HolmTum=1.0000
  Gemma: kontrollu_bozma geri_bildirim - amac          n=12 (0 olmayan  4) 0.254->0.232 fark=-0.022 [-0.066; +0.000] r=-0.60 pW=0.3750 pIsaret=0.3750 Holm=1.0000 HolmTum=1.0000
  Gemma: gercek_hata geri_bildirim - amac              n= 6 (0 olmayan  0) 0.906->0.906 fark=+0.000 [+0.000; +0.000] r=+0.00 pW=1.0000 pIsaret=1.0000 Holm=1.0000 HolmTum=1.0000
  Gemma: uretim ornekli - aciklama                     n=16 (0 olmayan  0) 0.000->0.000 fark=+0.000 [+0.000; +0.000] r=+0.00 pW=1.0000 pIsaret=1.0000 Holm=1.0000 HolmTum=1.0000
  Gemma: uretim dongu - ornekli                        n=16 (0 olmayan  0) 0.000->0.000 fark=+0.000 [+0.000; +0.000] r=+0.00 pW=1.0000 pIsaret=1.0000 Holm=1.0000 HolmTum=1.0000
-- b) Taban modeller arasi (14 test)
  Phi - Llama: kontrollu_bozma/amac                    n=12 (0 olmayan 10) 0.234->0.210 fark=-0.024 [-0.086; +0.036] r=-0.22 pW=0.5762 pIsaret=0.4648 Holm=1.0000 HolmTum=1.0000
  Phi - Llama: kontrollu_bozma/geri_bildirim           n=12 (0 olmayan  8) 0.254->0.240 fark=-0.014 [-0.075; +0.042] r=-0.11 pW=0.8438 pIsaret=0.6797 Holm=1.0000 HolmTum=1.0000
  Phi - Llama: gercek_hata/amac                        n= 6 (0 olmayan  5) 0.865->0.763 fark=-0.102 [-0.253; +0.067] r=-0.60 pW=0.3125 pIsaret=0.2500 Holm=1.0000 HolmTum=1.0000
  Phi - Llama: gercek_hata/geri_bildirim               n= 6 (0 olmayan  5) 0.506->0.906 fark=+0.400 [+0.130; +0.688] r=+1.00 pW=0.0625 pIsaret=0.0625 Holm=0.5000 HolmTum=1.0000
  Phi - Llama: uretim/aciklama                         n=16 (0 olmayan 11) 0.184->0.000 fark=-0.184 [-0.290; -0.090] r=-1.00 pW=0.0010 pIsaret=0.0010 Holm=0.0117 HolmTum=0.0400
  Phi - Llama: uretim/ornekli                          n=16 (0 olmayan  7) 0.196->0.000 fark=-0.196 [-0.354; -0.069] r=-1.00 pW=0.0156 pIsaret=0.0156 Holm=0.1562 HolmTum=0.5469
  Phi - Llama: uretim/dongu                            n=16 (0 olmayan 13) 0.313->0.000 fark=-0.313 [-0.469; -0.176] r=-1.00 pW=0.0002 pIsaret=0.0002 Holm=0.0034 HolmTum=0.0115
  Gemma - Llama: kontrollu_bozma/amac                  n=12 (0 olmayan 10) 0.234->0.254 fark=+0.021 [-0.033; +0.075] r=+0.27 pW=0.4922 pIsaret=0.4883 Holm=1.0000 HolmTum=1.0000
  Gemma - Llama: kontrollu_bozma/geri_bildirim         n=12 (0 olmayan 10) 0.254->0.232 fark=-0.022 [-0.091; +0.038] r=-0.09 pW=0.8457 pIsaret=0.5840 Holm=1.0000 HolmTum=1.0000
  Gemma - Llama: gercek_hata/amac                      n= 6 (0 olmayan  2) 0.865->0.906 fark=+0.041 [+0.000; +0.121] r=+1.00 pW=0.5000 pIsaret=0.5000 Holm=1.0000 HolmTum=1.0000
  Gemma - Llama: gercek_hata/geri_bildirim             n= 6 (0 olmayan  5) 0.506->0.906 fark=+0.400 [+0.130; +0.688] r=+1.00 pW=0.0625 pIsaret=0.0625 Holm=0.5000 HolmTum=1.0000
  Gemma - Llama: uretim/aciklama                       n=16 (0 olmayan 11) 0.184->0.000 fark=-0.184 [-0.290; -0.090] r=-1.00 pW=0.0010 pIsaret=0.0010 Holm=0.0117 HolmTum=0.0400
  Gemma - Llama: uretim/ornekli                        n=16 (0 olmayan  7) 0.196->0.000 fark=-0.196 [-0.354; -0.069] r=-1.00 pW=0.0156 pIsaret=0.0156 Holm=0.1562 HolmTum=0.5469
  Gemma - Llama: uretim/dongu                          n=16 (0 olmayan 13) 0.313->0.000 fark=-0.313 [-0.469; -0.176] r=-1.00 pW=0.0002 pIsaret=0.0002 Holm=0.0034 HolmTum=0.0115
-- d) LoRA modelleri: kosul (8 test)
  Phi-LoRA: kontrollu_bozma geri_bildirim - amac       n=12 (0 olmayan  7) 0.366->0.414 fark=+0.048 [-0.010; +0.125] r=+0.50 pW=0.2969 pIsaret=0.2188 Holm=1.0000 HolmTum=1.0000
  Phi-LoRA: gercek_hata geri_bildirim - amac           n= 6 (0 olmayan  3) 0.789->0.644 fark=-0.144 [-0.255; -0.041] r=-1.00 pW=0.2500 pIsaret=0.2500 Holm=1.0000 HolmTum=1.0000
  Phi-LoRA: uretim ornekli - aciklama                  n=16 (0 olmayan 14) 0.031->0.399 fark=+0.368 [+0.219; +0.503] r=+0.92 pW=0.0009 pIsaret=0.0007 Holm=0.0068 HolmTum=0.0359
  Phi-LoRA: uretim dongu - ornekli                     n=16 (0 olmayan 11) 0.399->0.516 fark=+0.117 [-0.004; +0.237] r=+0.59 pW=0.0879 pIsaret=0.0879 Holm=0.6152 HolmTum=1.0000
  Llama-LoRA: kontrollu_bozma geri_bildirim - amac     n=12 (0 olmayan  7) 0.670->0.708 fark=+0.038 [-0.011; +0.100] r=+0.36 pW=0.4688 pIsaret=0.3125 Holm=1.0000 HolmTum=1.0000
  Llama-LoRA: gercek_hata geri_bildirim - amac         n= 6 (0 olmayan  4) 0.779->0.781 fark=+0.002 [-0.155; +0.143] r=+0.00 pW=1.0000 pIsaret=1.0000 Holm=1.0000 HolmTum=1.0000
  Llama-LoRA: uretim ornekli - aciklama                n=16 (0 olmayan 14) 0.340->0.528 fark=+0.188 [+0.021; +0.353] r=+0.52 pW=0.0887 pIsaret=0.0527 Holm=0.6152 HolmTum=1.0000
  Llama-LoRA: uretim dongu - ornekli                   n=16 (0 olmayan  7) 0.528->0.470 fark=-0.057 [-0.142; +0.026] r=-0.29 pW=0.5781 pIsaret=0.3750 Holm=1.0000 HolmTum=1.0000
```

**D.2. 2. grup (`istatistik_grup2_3b.txt`)**

```text
-- ek a) taban modellerde kosul (geri_bildirim - amac) (3 test, Holm aile icinde)
  Llama: geri_bildirim - amac                    n=16 0.239->0.228 fark=-0.012 [-0.052; +0.028] (0 olmayan 15) r=-0.13 pW=0.6788 pIsaret=0.5940 Holm=1.0000
  Phi: geri_bildirim - amac                      n=16 0.184->0.193 fark=+0.009 [-0.017; +0.037] (0 olmayan 12) r=+0.21 pW=0.5693 pIsaret=0.5576 Holm=1.0000
  Gemma: geri_bildirim - amac                    n=16 0.193->0.206 fark=+0.013 [-0.001; +0.032] (0 olmayan  6) r=+0.62 pW=0.2188 pIsaret=0.1875 Holm=0.6562
-- ek b) taban modeller arasi (4 test, Holm aile icinde)
  Phi - Llama: amac                              n=16 0.239->0.184 fark=-0.055 [-0.103; -0.008] (0 olmayan 16) r=-0.56 pW=0.0507 pIsaret=0.0432 Holm=0.2026
  Phi - Llama: geri_bildirim                     n=16 0.228->0.193 fark=-0.035 [-0.068; +0.002] (0 olmayan 16) r=-0.50 pW=0.0833 pIsaret=0.0753 Holm=0.2498
  Gemma - Llama: amac                            n=16 0.239->0.193 fark=-0.046 [-0.094; +0.002] (0 olmayan 16) r=-0.43 pW=0.1439 pIsaret=0.0892 Holm=0.2877
  Gemma - Llama: geri_bildirim                   n=16 0.228->0.206 fark=-0.021 [-0.054; +0.011] (0 olmayan 16) r=-0.35 pW=0.2312 pIsaret=0.2341 Holm=0.2877
-- ek d) LoRA modellerinde kosul (2 test, Holm aile icinde)
  Llama-LoRA: geri_bildirim - amac               n=16 0.232->0.259 fark=+0.027 [-0.024; +0.078] (0 olmayan 15) r=+0.28 pW=0.3591 pIsaret=0.3234 Holm=0.7183
  Phi-LoRA: geri_bildirim - amac                 n=16 0.202->0.220 fark=+0.017 [-0.023; +0.055] (0 olmayan 14) r=+0.26 pW=0.4263 pIsaret=0.4224 Holm=0.7183
```

