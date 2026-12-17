# See speed along a trip

Select a trip and tap or click its route to see the speed and time of the GPS reading assigned to that section. The time is the recording time, not an exact estimate of when you passed the spot. Grey means there was no speed reading.

In Settings, turn **Colour routes by speed** off to use the usual route colours. Leave the speed limits field empty for a gradient from green to red based on the fastest reading in view. With several trips on screen, they share the same scale.

For fixed colours, enter four increasing whole numbers in km/h, for example **30, 55, 80, 130**. Each limit is included in its band: green through 30, yellow through 55, orange through 80, red through 130 and violet above 130. These colours do not indicate road speed limits.

A dashboard can also supply defaults. Personal settings take precedence. The legend and popup follow your display units.

```yaml
type: custom:people-map-card
speed_zones_kmh: [30, 55, 80, 130]
```

![Speed bands, a reading and compact trip statistics on a fictional route](../images/route-speed-demo.png)

This example uses a fictional street map and invented readings, not a real trip.
