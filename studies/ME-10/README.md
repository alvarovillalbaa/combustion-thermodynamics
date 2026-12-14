# ME-10 · Compression choice and heat capacity

**Do ideal constant-heat-capacity compression choices survive temperature-dependent heat capacity?**

At constant specific heat the training screen chose **10:1 compression**. A temperature-dependent law selected **11:1**. On the variable-property holdout, 10:1 violated no screens and 11:1 violated **2 of 9**. Across all nine states, including violations, mean ideal efficiencies were 56.09% and 57.54% respectively. The apparent efficiency gain therefore spans unequal feasibility.

## What was measured

This closed air-standard Otto cycle uses isentropic compression and expansion, constant-volume heat addition and rejection, and inlet pressure 100 kPa. Specific heat at constant volume is 0.718 + b(T − 300) kJ/(kg·K). Each model uses an assumed slope b of 0, 0.00013 or 0.00017 kJ/(kg·K²). Temperature is in K. The numerical solver inverts the energy and ideal-gas entropy integrals on each leg.

Nineteen compression ratios face imposed peak screens of 2250 K and 7500 kPa on two training inputs. Each selected ratio faces three held-out inlet temperatures and three heat inputs under all three property laws. The fixed-property solver recovers the analytical Otto efficiency. Independent pressure–volume quadrature differs from the energy balance by at most 6.0 × 10⁻⁶ relative on the held-out events.

There is no reaction kinetics, gas exchange, ignition timing, knock model, wall loss or durability prediction. These ideal cycles cannot select fuel or establish engine settings. Before pursuing those questions, compare a published thermal reference and bound the property law against documented gas data.

## Scope and reproducibility

The [Cantera engine example](https://www.cantera.org/stable/examples/python/reactors/ic_engine.html) illustrates a possible future reactor-based comparison. This pilot solves only an air-standard thermodynamic cycle.
All values are explicit study assumptions or synthetic outputs. Held-out conditions were excluded from selection. They were visible to the author.

[Study protocol](protocol.json) · [Calculation](run.py) · [First result and case records](result.json)

Run `python3.12 -B run.py --verify` in this directory. The standard-library runner recomputes the cases and checks exact JSON bytes, including source, protocol and input hashes. The original runtime was CPython 3.12.14. A different math library can change the last digits. Preserve any discrepancy for investigation. The capture option uses exclusive creation to protect the initial record.
