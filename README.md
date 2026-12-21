# Car weight and road wear

**[Try the live calculator](https://komheim.github.io/car-weight-to-damage-on-roads/)** · Adjust both weights in your browser and watch the curve update.

How much difference does an extra 750 kg make? Going from 1,500 to 2,250 kg makes a car **50% heavier**. The fourth-power model estimates **5.06 times as much pavement wear per pass**.

![The Python calculator plots a 1,500 kg reference car and a 2,250 kg comparison car on the wear curve.](docs/calculator.png)

## Run the Python calculator

Download [road_wear.py](road_wear.py) and run it with Python 3. The interactive chart uses Tkinter. No third-party packages are required.

```bash
python3 road_wear.py
```

On Windows, use `py road_wear.py`. Enter each car's loaded weight in whole kilograms, from 1 to 9,999. The chart updates as you type. The green point marks the reference car at 1×. The orange point shows the car you're comparing.

## Compare several cars in the terminal

Pass one or more weights to print a table without opening a window. The reference defaults to 1,500 kg. Use `--reference` to change it.

```bash
python3 road_wear.py 1000 1250 1500 2000 --reference 1000
```

![Terminal output showing wear ratios of 1.00, 2.44, 5.06 and 16.00 for four cars.](docs/terminal.png)

## Compare by axle load

The browser and Python window open in quick car mode. Use total weights only when both vehicles have the same number of axles and each corresponding axle carries the same share of the vehicle's weight.

For cars, buses or trucks with different load distributions or axle counts, select **Compare by axle load**. Add or remove rows for each vehicle and enter the loaded weight on each axle in kilograms. Each vehicle needs at least one axle. Every load must be positive and finite. The calculator shows the totals but never derives axle loads from them.

### Synthetic example

These invented loads illustrate the calculation. They are neither measurements nor standard bus configurations.

| Vehicle | Axle loads (kg) | Total (kg) | Estimated relative pavement wear per pass |
| --- | --- | ---: | ---: |
| Reference car | 900 + 600 | 1,500 | 1× |
| Heavier car | 1,350 + 900 | 2,250 | 5.0625× |
| Two-axle vehicle | 6,000 + 10,000 | 16,000 | 14,376.99× |
| Three-axle vehicle | 6,000 + 5,000 + 5,000 | 16,000 | 3,240.42× |

Both 16,000 kg vehicles have the same total weight. Replacing the 10,000 kg load with two 5,000 kg loads reduces that part of the score to one eighth. Including the unchanged 6,000 kg axle, the two-axle vehicle scores about **4.44×** as much as the three-axle vehicle.

![Synthetic comparison of a 1,500 kg reference car and a 16,000 kg three-axle vehicle.](docs/axle-comparison.png)

Run the pictured comparison in the terminal by supplying both lists. Add one number per axle. Omit the total weights and the quick mode's `--reference` option.

```bash
python3 road_wear.py --reference-axles 900 600 --axles 6000 5000 5000
```

## How the estimate works

The [Transport Research Laboratory's guide to axle loads](https://www.gov.uk/research-for-development-outputs/orn40-a-guide-to-axle-load-surveys-and-traffic-counts-for-determining-traffic-loading-on-pavements) describes an approximate fourth-power relationship between axle load and pavement damage. For two cars with the same number of axles and the same front-to-rear weight distribution, each axle load changes in proportion to total weight.

```python
relative_wear = (weight / reference) ** 4
```

Doubling the weight gives 16× the estimated wear. Halving it gives 1/16 as much. For explicit axle loads, the calculator applies the fourth power to each load before adding the contributions.

```python
def score(loads):
    return sum(load_kg ** 4 for load_kg in loads)

relative_wear = score(comparison_loads) / score(reference_loads)
```

The reference is always 1×. Both modes give a simplified index for one pass on the same road. The index does not measure damage, give official equivalent single axle load (ESAL) values, estimate repair costs or propose a road tax. It ignores axle-group interactions, tires and pavement conditions.

## Tests

Run `python3 -m unittest -v test_road_wear` for the Python tests. To include browser tests, install Playwright and Chromium first.

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 -m unittest -v
```

The browser tests open the local HTML file. Set `CHROMIUM_PATH` to use an existing Chromium executable.

[MIT license](LICENSE)
