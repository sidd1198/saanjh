# What the F-07 snapshot means

**Illustrative simulation data.** The supplied SAANJH Team Phoenix Challenge 03 deck and setup brief define the example. No utility telemetry, hardware, customer records, messages or transactions are involved. All clock times are Asia/Kolkata.

## Inputs and calculation

- Slide 10's embedded chart has 14 half-hourly baseline samples from 17:00 through 23:30. The CSV copies those samples exactly. They already include the loads of 2,000 homes plus shops on one 11 kV feeder. Adding participating loads again would double count demand.
- The maximum sample is 2,400 kW at 20:00. The assumed 2,200 kW limit gives a 200 kW gap. The first maximum wins any tie. The limit is a scenario parameter with no electrical certification.
- Slides 3 and 8 supply the home assumptions. One participating inverter supports 300 W of its own AC load. The proposed 19:30–21:00 window requires 0.30 × 1.5 = 0.45 kWh AC per home. At 85% efficiency the battery would supply 0.5294118 kWh. A full 1.8 kWh nominal battery would end at 70.5882%. Charge must start at 89.4118% or more for this event, using the unrounded threshold. Ending exactly at 60% is eligible. The slider uses whole percentage points.
- Default homes have full valid charge, zero monthly events, no faults or overrides and no earlier event today. Missing or invalid telemetry, overrides, faults, skips, prior daily use and insufficient reserve exclude a home. Out-of-range inputs fail validation. A household that could cover only part of the window is excluded upfront. Battery ageing and early termination are outside this snapshot.
- Bulk skips count down from the highest fictional ID. Preview home H-0001 can skip independently. A set prevents double counting. Increasing enrollment changes which IDs bulk skips represent. The preview choice persists across reruns in the same browser session.
- Sort eligible homes by monthly events, then ID. For identical loads the minimum number is the ceiling of gap watts divided by 300. Limit the count to availability. More homes cannot improve this minimum. Selection uses integer watts and reports residual overload, allowing the final whole home to exceed the requested relief by less than 300 W.

## Differences from the slides

Slide 7 rounds the dispatch to 200 kW and includes examples of last-event delivery, skips and credits. Those examples supply no observations for this demo. With 700 homes, the **available** 210 kW in slide 10 exceeds the need. Dispatching 667 homes gives **200.1 kW**, leaving **2,199.9 kW**. Slide 10's second curve instead reaches exactly 2,200 kW and includes later recharge. The console uses only the baseline and a calculated peak point. It makes no assertion about 19:30, 20:30 or later demand. The battery figure is a window eligibility calculation, never measured delivery.

The deck's **48 of 60** one-hour cuts avoided is a conditional expectation. With independent uniformly distributed shortfalls from 50 to 250 kW and 210 kW always available, the covered fraction is (210 − 50) / (250 − 50) = 0.8. Multiplying by 60 gives 48. This is neither a result of the local peak calculation nor field evidence. Skips, transformer constraints, timing and recharge can change it. The 80% charging efficiency belongs to a later model.

Slide 4's sequence is expanded to include DISCOM approval as specified in slide 11 and the brief. Claims about approval, outage prevention, costs, service payments or safety cannot be inferred here. No export to the grid or between homes is modeled.
