# hass-tauron-elicznik-api

Independent Home Assistant integration for TAURON eLicznik.

**Paused as of 2027-01-01 pending reliable portal readings.** This project is
pre-alpha. There is no installable integration or HACS release on main.
See the [project plan](https://github.com/ergo5/hass-tauron-elicznik-api/issues/1) for scope and dependencies.

## Why validation is paused

The G13 portal displayed zero consumption in all three zones across several
days while the readings view explicitly reported missing data for an overlapping
period. The monthly power view also displayed a non-zero average. These views
may have different coverage. The cause and the API's quality flags are unverified.

A zero summary alone cannot establish zero consumption. Preserve confirmed
history during gaps. Keep provisional data separate from confirmed totals.
Never infer hourly consumption from a monthly average.

## Work available for review

Each row lists draft pull requests in dependency order. The two chains have
not been tested together in Home Assistant.

| Area | Drafts | Remaining validation |
| --- | --- | --- |
| Reading quality | [#10](https://github.com/ergo5/hass-tauron-elicznik-api/pull/10) → [#14](https://github.com/ergo5/hass-tauron-elicznik-api/pull/14) → [#15](https://github.com/ergo5/hass-tauron-elicznik-api/pull/15) | Map provider quality flags and normalize interval starts before calculating totals. |
| Portal client | [#11](https://github.com/ergo5/hass-tauron-elicznik-api/pull/11) → [#12](https://github.com/ergo5/hass-tauron-elicznik-api/pull/12) → [#13](https://github.com/ergo5/hass-tauron-elicznik-api/pull/13) | Verify authenticated responses, account selection and session renewal with the integration client. |

Offline tests cover synthetic responses, session failures, corrections, missing
intervals and 23/24/25-hour days in Europe/Warsaw. The Python client retrieved
the public login form. The signed-in observations came from a browser session.

## Checks before resuming

1. Check both previously missing days and recent closed days. Record the last
   actual measurement time separately from the request time.
2. Compare a working day and a holiday. Verify hourly coverage in UTC against
   Warsaw calendar boundaries, including repeated hours. Check the T1/T2/T3
   sum against the daily total and corresponding register differences where
   available. Account for rounding and register resets.
3. Confirm timestamp conventions, units, estimate markers and corrections
   before importing history. Keep active energy (kWh), reactive energy (kvarh)
   and power (kW) separate.
4. After review, validate repeated imports and recovery in an isolated HA lab.
   Check that missing data cannot overwrite confirmed readings or double-count
   energy. Keep credentials, account identifiers and raw responses out of Git.

## Planned scope

- G13 historical pricing and full bill simulation including fixed fees (#4, #5).
- Optional HAN comparison and discrepancy alerts only (#6). HAN never fills
  portal gaps or contributes a second consumption series.
- Energy Dashboard and optional Lovelace views (#7).
- Separate import/export channels, net metering and net billing (#8).
- Independent distribution and purchase pricing options (#9).

Release gates include PL/EN setup guidance, pytest, Hassfest and HACS checks.
The first beta is planned as a custom HACS repository.
