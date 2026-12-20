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

## How the estimate works

The [Transport Research Laboratory's guide to axle loads](https://www.gov.uk/research-for-development-outputs/orn40-a-guide-to-axle-load-surveys-and-traffic-counts-for-determining-traffic-loading-on-pavements) describes an approximate fourth-power relationship between axle load and pavement damage. For two cars with the same number of axles and the same front-to-rear weight distribution, each axle load changes in proportion to total weight.

```python
relative_wear = (weight / reference) ** 4
```

Doubling the weight gives 16× the estimated wear. Halving it gives 1/16 as much. This is a power law. The result compares one pass over the same pavement and cannot predict repair costs or road lifespan. Actual wear also depends on pavement construction, condition and tire pressure.

## Tests

Run `python3 -m unittest -v` from the repository root.

[MIT license](LICENSE)
