# Requirement Allocation Evaluation by Device Class

This table evaluates the **current class allocation**, not the technical merit or drafting quality of the abstract requirement. CLOUD and MOBILE / PC Software are excluded because they are terminal services/software categories rather than the requested Classes 0-7 device classes.

## Evaluation basis

For each of the 117 abstract requirements and each of the eight classes, I:

1. treated a relation to an abstract requirement as the current allocation;
2. compared the requirement subject to the class definition, classification heuristic, examples, and gateway subtype definitions in the overview;
3. distinguished a broad class-wide obligation from a topology-, protocol-, or interface-conditional obligation; and
4. classified an absent allocation as a skip only after checking that the class does not contain the capability or role named by the requirement.

A requirement that is applicable only to some members or a subtype of a class is judged **incorrectly allocated** at the broad class level unless the allocation is explicitly conditional or represented by a subtype. SPL-010a and SPL-010b are treated as option refinements of SPL-010, so they do not require a second direct allocation.

## Legend

| Code | Meaning | Proposed action |
| --- | --- | --- |
| **CA** | Correctly allocated | Keep the current relation. |
| **IA** | Incorrectly allocated | Remove or scope the relation to the applicable subtype/condition. |
| **CS** | Correctly skipped | Keep it absent at class level. |
| **IS** | Incorrectly skipped | Add the class refinement. |

## Result summary

| Status | Cells | Interpretation |
| --- | ---: | --- |
| **CA** | 573 | Current class allocations supported by the class definition. |
| **IA** | 42 | Current allocations broader than the class or requirement scope. |
| **CS** | 293 | Absent allocations supported by the class definition. |
| **IS** | 28 | Missing allocations supported by the class definition. |

Coverage checked: **117 requirements x 8 classes = 936 cells**.

### By class

| Class | CA | IA | CS | IS |
| --- | ---: | ---: | ---: | ---: |
| **C0 - Telematics** | 62 | 1 | 38 | 16 |
| **C1 - Multi-Segment with Wireless** | 77 | 1 | 38 | 1 |
| **C2 - Vehicle Gateway** | 73 | 35 | 8 | 1 |
| **C3 - Multi-Segment with Untrusted Wired Connection** | 73 | 1 | 37 | 6 |
| **C4 - Multi-Segment** | 72 | 1 | 43 | 1 |
| **C5 - Single-Segment High Risk** | 72 | 1 | 43 | 1 |
| **C6 - Single-Segment Medium Risk** | 72 | 1 | 43 | 1 |
| **C7 - Single-Segment Low Risk** | 72 | 1 | 43 | 1 |

## Principal findings

- **Class 2 gateway scope is overbroad and mixed.** Its heuristic covers Boundary Gateways and Untrustworthy Gateways, but its 34 gateway allocations mix Boundary Gateway, CAN/J1939 protocol-specific, and Boundary Potential Pivot controls. Split these allocations by topology and protocol; do not leave them as one C2 `SHALL`.
- **Class 3 is missing the Boundary Potential Pivot set.** All five NGW requirements exactly match the C3 definition and are currently skipped.
- **Class 0 is missing several generic device controls.** Logging, rate limiting, session timeout, customer-data export, key revocation, anti-reverse-engineering, secure hardware, firmware rollback resistance, and secure-language/proof controls are supported by telematics examples but absent from the C0 relation set.
- **SCP-090 is over-allocated.** Its statement is specifically for telematics-device-to-server communications, so the broad allocations to Classes 1-7 do not follow from their class heuristics.
- **SCP-093 is omitted everywhere.** Every device class currently receives cryptographic authentication/update/key-management controls, so superseded-key invalidation should also be allocated to every device class.
- **Expected skips include wireless controls for Classes 2-7, SCP-060 for Classes 4-7, backend-only P-030/SCP-050, and direct allocations of SPL-010a/SPL-010b beneath SPL-010.**

## Full allocation matrix

| Abstract requirement | Subject | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | Evaluation rationale |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| `AA-010` | Audit and Accountability | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-010` | Protecting Data on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-020` | Protecting Actions on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-030` | Access Control | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-040` | Access Control | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-041` | Access Control | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-050` | Access Control | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-060` | Access Control | **CA** | **CA** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | Wireless-inventory control: directly implied only for Classes 0 and 1; Classes 2-7 have no wireless interface by definition. |
| `AC-061` | Access Control | **CA** | **CA** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | Wi-Fi security is conditional within the wireless classes; it is not applicable to non-wireless Classes 2-7. |
| `AC-062` | Access Control | **CA** | **CA** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | Bluetooth security is conditional within the wireless classes; it is not applicable to non-wireless Classes 2-7. |
| `AC-063` | Access Control | **CA** | **CA** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | Wireless cryptography agility follows the wireless classes; Classes 2-7 are not wireless by definition. |
| `AC-070` | Identification and Authentication | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `AC-080` | Device-Local Authentication | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `CM-010` | Protecting Actions on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `CM-020` | Configuration Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `CM-030` | Configuration Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `CM-040` | Configuration Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `IA-010` | Identification and Authentication | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `IA-020` | Identification and Authentication | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `IA-030` | Identification and Authentication | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `IR-010` | Incidence Response | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `M-010` | Maintenance | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `M-020` | Maintenance | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `M-030` | Disposal of Goods | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `M-031` | Disposal of Goods | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `M-032` | Disposal of Goods | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `M-040` | Maintenance | **IA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | The control is limited to safety-related services; the Class 0 telematics heuristic does not itself establish a safety service. |
| `P-010` | Planning | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `P-020` | Planning | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `P-030` | Planning | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | Open Telematics API is a provider/backend capability, not a capability of an onboard device class. |
| `PS-010` | Personnel Security | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `RA-010` | Risk Assessment | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `RA-020` | Risk Assessment | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SAA-010` | Security Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SAA-020` | Security Assessment and Authorization | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SAA-030` | System and Service Acquisition | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SAA-040` | System and Service Acquisition | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SAA-050` | Security Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-010` | Protecting Communications paths for systems | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-011` | Protecting Communication paths for systems | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-020` | Protecting Data on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-030` | Protecting Data on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-040` | Protecting Data on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-050` | Protecting Data in the Backend | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | Cross-customer logical segmentation is a multi-tenant backend concern, not an onboard class control. |
| `SCP-060` | Protecting Vehicle Network Escalation from Devices | **CA** | **CA** | **CA** | **CA** | **CS** | **CS** | **CS** | **CS** | Vehicle-network command limitation follows a path exposed to telematics/untrusted access (Classes 0-3), not the all-trusted or single-segment Classes 4-7. |
| `SCP-090` | System and Communication Protocols | **CA** | **IA** | **IA** | **IA** | **IA** | **IA** | **IA** | **IA** | The statement specifically pinpoints telematics-device-to-server communications; WAN/internet connectivity is the Class 0 heuristic, while Class 1 only establishes a wireless link. |
| `SCP-091` | System and Communication Protocols | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-093` | Key Revocation | **IS** | **IS** | **IS** | **IS** | **IS** | **IS** | **IS** | **IS** | Superseded-key revocation is applicable to every device class because the allocated authentication, secure-update, and key-management controls assume cryptographic keys. |
| `SCP-092` | System and Communication Protocols | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-100` | System and Communication Protocols | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-110` | System and Communication Protocols | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-120` | Unique API Keys and API Passwords | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-130` | System and Communication Protocols | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SCP-140` | Protecting Data on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-010` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-011` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-020` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-021` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-030` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-040` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-041` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-060` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-070` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-071` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-080` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-081` | Protecting Firmware on Devices | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-090` | Vulnerability Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-100` | Incident Response | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-110` | Vulnerability Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-120` | Vulnerability Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-130` | Vulnerability Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-140` | Vulnerability Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-150` | Vulnerability Management | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-170` | System and Information Integrity | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-171` | System and Information Integrity | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-180` | Secure Software Development Lifecycle (SDLC) | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-190` | Software Resiliency / Code Protections | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SII-200` | System and Information Integrity | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `HW-010` | Secure Hardware Platform | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `RB-010` | Rollback Resistance | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SPL-010` | Secure Programming Language or Proofs | **IS** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | **CA** | Generic device or supplier control supported by the class examples and not contradicted by the class topology. |
| `SPL-010a` | Memory-safe Programming Language or Subset | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | This is an option refining SPL-010 rather than a separate class-level allocation; allocating SPL-010 already carries the option set. |
| `SPL-010b` | Formally Verified Programming | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | **CS** | This is an option refining SPL-010 rather than a separate class-level allocation; allocating SPL-010 already carries the option set. |
| `AGW-S-000` | Gateway Configuration Protected | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-001` | Conditionally Prevents OTA | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-002` | Prevents DoS | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-003` | Prevents Spoofing | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-004` | Prevents Exfiltration | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-005` | Conditionally Prevents Elevation | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-006` | Prevents Data Loss | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-007` | Preserves High Side Operation | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-008` | Security Assurance | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-009` | Preserves Performance | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-010` | Mode Switch Interlock | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `AGW-S-011` | Mode Switch Indicated | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Gateway control: Class 2 is broader than UND<->TND because it also permits Untrustworthy Gateways (UND<->UND). The current unconditional C2 allocation is overbroad; allocate to a Boundary Gateway subtype instead. |
| `CGW-S-001` | Performant | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-005a` | Won't Drop Frames | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-005b` | No Priority Inversion | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-005c` | Preserves Ordering | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-005d` | FIFO but Also Priority | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-005e` | Preserves Jitter | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-006` | Prevents Bus Flood Attacks | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-007` | Prevents (Simple) Frame Spoofing | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-008a` | Prevents Adaptive Frame Spoofing | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-008b` | Prevents Error Passive Attack Step | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-008c` | Prevents Double Receive Attack | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-008d` | Prevents Bus-Off Attack | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-008e` | Prevents Freeze Doom Loop Attack | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `CGW-S-013` | Impervious to Janus Attack | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | CAN-gateway control: it applies only to the CAN subset of Boundary Gateways, but the Class 2 heuristic permits other protocols and UND<->UND gateways. Move this to a CAN Boundary Gateway subtype. |
| `J1939GW-S-039` | Prevents J1939 Address Spoofing | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | J1939-gateway control: it applies only to the J1939 subset of Boundary Gateways, but Class 2 is not constrained to J1939. Move this to a J1939 Boundary Gateway subtype. |
| `J1939GW-S-029` | Prevents Address Claim Attacks | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | J1939-gateway control: it applies only to the J1939 subset of Boundary Gateways, but Class 2 is not constrained to J1939. Move this to a J1939 Boundary Gateway subtype. |
| `J1939GW-S-089` | Impervious to Address Claim Attacks | **CS** | **CS** | **IA** | **CS** | **CS** | **CS** | **CS** | **CS** | J1939-gateway control: it applies only to the J1939 subset of Boundary Gateways, but Class 2 is not constrained to J1939. Move this to a J1939 Boundary Gateway subtype. |
| `NGW-S-001` | Security Assurance | **CS** | **CS** | **IA** | **IS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Potential Pivot control: the Class 3 definition is exactly a multi-segment device with UND and TND that does not normally gateway; all five NGW controls are skipped incorrectly. |
| `NGW-S-002` | Won't Transport | **CS** | **CS** | **IA** | **IS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Potential Pivot control: the Class 3 definition is exactly a multi-segment device with UND and TND that does not normally gateway; all five NGW controls are skipped incorrectly. |
| `NGW-S-003` | Won't Translate | **CS** | **CS** | **IA** | **IS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Potential Pivot control: the Class 3 definition is exactly a multi-segment device with UND and TND that does not normally gateway; all five NGW controls are skipped incorrectly. |
| `NGW-S-004` | Won't Filter, Drop or Rate Limit | **CS** | **CS** | **IA** | **IS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Potential Pivot control: the Class 3 definition is exactly a multi-segment device with UND and TND that does not normally gateway; all five NGW controls are skipped incorrectly. |
| `NGW-S-005` | Won't Encapsulate | **CS** | **CS** | **IA** | **IS** | **CS** | **CS** | **CS** | **CS** | Abstract Boundary Potential Pivot control: the Class 3 definition is exactly a multi-segment device with UND and TND that does not normally gateway; all five NGW controls are skipped incorrectly. |

## Class definitions used

- Gateway type definitions and TND/UND heuristics: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/docs/overview.sdoc`
- Baseline abstract requirements: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/all_common/baseline_ecu.sdoc`
- Gateway abstract requirements: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/all_common/vehicle_gateway_controls.sdoc`
- C0 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_0_telematics/class_0_telematics.sdoc`
- C1 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_1_wireless_multiseg/class_1_wireless_multiseg.sdoc`
- C2 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_2_gateway/class_2_gateway.sdoc`
- C3 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_3_multiseg_untrusted/class_3_multiseg_untrusted.sdoc`
- C4 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_4_multiseg/class_4_multiseg.sdoc`
- C5 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_5_single_seg_high_risk/class_5_single_seg_high_risk.sdoc`
- C6 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_6_single_seg_med_risk/class_6_single_seg_med_risk.sdoc`
- C7 current allocations and local heuristic/examples: `/workspaces/nmfta-vehicle_cybersecurity_requirements/nmfta-repo/nmfta-vehicle_cybersecurity_requirements/requirements/class_7_single_seg_low_risk/class_7_single_seg_low_risk.sdoc`

## Interpretation boundary

This is an allocation review, not a claim that every requirement is implemented identically. Where a requirement itself says "if present," "where applicable," or "safety-related," the class allocation can be retained and the supplier can record not-applicable verification for a specific device. The gateway finding is different: the class definition explicitly contains mutually exclusive topology/protocol subtypes, so the class-wide `SHALL` statement is structurally broader than the abstract control.
