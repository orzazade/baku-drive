// Writes the numbers of the motorcycle for the game, out of the browser ride: so both ride the same. All numbers of the feel stand in ONE place, `rideFeel` in the config.js of that project.
//   node tools/bike-numbers.mjs [folder of project-ride]     writes unreal/Source/BakuDrive/ProjectRide/BikeNumbers.h
//   add --physics to copy its physics files again as well
import { copyFileSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const words = process.argv.slice(2);
const from = `${(words.find((word) => !word.startsWith('--')) ?? `${root}../baku-drive/target/moto/project-ride`).replace(/\/$/, '')}/`;
const to = `${root}unreal/Source/BakuDrive/ProjectRide/`;
const { makeConfig, BIKES } = await import(pathToFileURL(`${from}src/garage.js`));
const { rideFeel } = await import(pathToFileURL(`${from}src/config.js`));

const header = readFileSync(`${from}native/physics.hpp`, 'utf8');
const names = [...header.split('#define CONFIG_NUMBERS(X)')[1].split('#define')[0].matchAll(/X\((\w+)\)/g)].map((found) => found[1]);
const tables = header.match(/Table (torqueCurve[^;]*);/)[1].split(',').map((name) => name.trim());
const number = (value) => { if (!Number.isFinite(value)) throw new Error(`not a number: ${value}`); return String(value); };

function write(name, bike) {
  const cfg = { ...makeConfig({ bike, ride: 'ours', road: 'dry' }), crashes: 1 };
  const lines = names.map((key) => `\t\tcfg.${key} = ${number(cfg[key] ?? 0)};`);
  for (const key of tables) {
    lines.push(`\t\tcfg.${key}.count = ${cfg[key].length};`);
    cfg[key].forEach(([a, b], i) => lines.push(`\t\tcfg.${key}.points[${i}][0] = ${number(a)}; cfg.${key}.points[${i}][1] = ${number(b)};`));
  }
  lines.push(`\t\tcfg.gearCount = ${cfg.gears.length};`);
  cfg.gears.forEach((ratio, i) => lines.push(`\t\tcfg.gears[${i}] = ${number(ratio)};`));
  return `\tinline Config ${name}()\n\t{\n\t\tConfig cfg;\n${lines.join('\n')}\n\t\treturn cfg;\n\t}\n`;
}

const { hands, eyesTilt, behindTilt, headFollow } = rideFeel;
writeFileSync(`${to}BikeNumbers.h`, `// Written by tools/bike-numbers.mjs out of the browser ride. Do not change it here: change config.js or garage.js there and run the script again.
#pragma once

#include "physics.hpp"

namespace BikeNumbers
{
	// The rider's hands, in parts per second, and the head behind the camera.
	inline constexpr double GasOn = ${hands.gasOn}, GasOff = ${hands.gasOff}, Steer = ${hands.steer};
	inline constexpr double EyesTilt = ${eyesTilt}, BehindTilt = ${behindTilt}, HeadFollow = ${headFollow};

${write('Voge', 'voge')}
${write('Fast', 'super')}}
`);
if (words.includes('--physics')) {
  for (const file of ['physics.cpp', 'physics.hpp', 'tyre.hpp']) copyFileSync(`${from}native/${file}`, to + file);
  copyFileSync(`${from}LICENSE`, `${to}LICENSE`);
}
console.log(`BIKE NUMBERS OK, ${names.length} numbers and ${tables.length} tables for ${Object.keys(BIKES).length > 1 ? 'two bikes' : 'one bike'}`);
