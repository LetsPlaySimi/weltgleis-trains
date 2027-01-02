# Making sounds for a vehicle: what we have learned so far

This is for whoever gives the next locomotive its sound. It collects what was found out on 2027-01-01 and 2027-01-02, when the game got its
sound and the class 193 its motors. Most of it was measured. What a person has judged by ear is in [Verdicts](#11-verdicts). What is neither is
marked as an **estimate**.

Read these first, they are not repeated here:

- [sound.md](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/sound.md): how the game mixes, the format of `sounds.json`, all inputs
- [CONTRIBUTING.md](../CONTRIBUTING.md): rules and limits
- [vehicles/class-193/sounds.json](../vehicles/class-193/sounds.json): a finished example
- [tools/sounds](https://github.com/LetsPlaySimi/weltgleis/tree/main/tools/sounds): the scripts that cut everything in the game

Contents: [Rules](#1-rules-and-licences) · [Finding recordings](#2-finding-recordings) · [What a train sounds like](#3-what-a-train-sounds-like) ·
[Choosing](#4-choosing-a-recording) · [Preparing](#5-preparing-it) · [Holding a speed](#6-holding-a-speed-without-a-loop) ·
[Pitch and layers](#7-pitch-and-layers) · [The cab](#8-the-cab) · [Single sounds](#9-single-sounds) · [Checking](#10-checking) ·
[Verdicts](#11-verdicts) · [Mistakes](#12-mistakes-and-how-to-avoid-them) · [Recording yourself](#13-recording-yourself) ·
[Still missing](#14-still-missing)

## The ten things that matter most

1. **Only real recordings.** No oscillator, no generated noise, nothing made by AI. If there is no recording, the sound stays away.
2. **The recording decides, not the processing.** A wiper that is hardly louder than the cab around it cannot be rescued. Look for another one.
3. **Never let a short piece go round.** People hear a loop at once, also one made of tiny grains.
4. **One recording can hold several sounds** that follow different things, such as the engine and the whine of the gears. Each needs its own layer.
5. **Tie the sound to what causes it:** pitch to the speed of the wheels or of the engine, loudness to the effort. Never to time.
6. **Do not read a recording much faster or slower.** About 16 % is safe. Beyond that, look for another place or another recording.
7. **A wrong motor is worse than none.** The scale of a Taurus on a class 101 would be noticed immediately.
8. **Write down author, page, licence and changes when you download,** not at the end.
9. **Measure, then let somebody listen.** Numbers find clicks, loops and wrong pitches. They do not say whether it sounds good.
10. **Ask about few, clearly different versions.** Fine differences that a meter shows are often not heard at all.

## 1. Rules and licences

| Allowed | Not allowed |
| --- | --- |
| CC0, CC BY, CC BY-SA, in the versions that [sound.md](https://github.com/LetsPlaySimi/weltgleis/blob/main/docs/sound.md#soundsjson) lists | Anything with NC (not commercial) or ND (no changes) |
| Your own recordings under one of these | "Public Domain Mark" and "released into the public domain": that is a remark, not one of our licences |
| A written permission that names one of these licences | "Yes, you may use it": others pass the game on, so the licence has to be named |

- **Read the licence on the page where the author published it,** not in a search result or a collection.
- **CC BY-SA stays CC BY-SA.** Whatever is cut from such a recording keeps that licence.
- **Look at the author.** Several sounds on Freesound that looked right were made with a synthesiser or came out of another simulator. The
  description often says so, sometimes only the other uploads do.
- If a page names no version of the licence, leave the number out in `sounds.json` (`CC-BY`).
- **YouTube:** only videos marked "Creative Commons Attribution" count. The mark covers the licence, but the terms of YouTube do not allow saving
  videos outside its own functions. The clean way is to ask the channel for the original, which also sounds better.
- **Measuring is something else than using.** The speeds of the class 193 and the tone colour of the horns were measured in videos that are
  not in the game. Say in a comment what was measured where.

## 2. Finding recordings

| Place | Good for | Mind |
| --- | --- | --- |
| [radio aporee](https://aporee.org/maps/) on archive.org | Whole scenes: departures, passing trains, cabs, coaches | Mostly CC BY(-SA) 3.0; often much rumble below 80 Hz |
| [Freesound](https://freesound.org/) | Single sounds: blows, doors, air, switches, compressors | Filter by licence. Previews are compressed; the originals need an account |
| [Wikimedia Commons](https://commons.wikimedia.org/) | Trains by class, also the sound of videos | Refuses many requests in a short time |
| YouTube, filter "Creative Commons" | Cab rides, modern locomotives | See above; the sound is compressed, which is mostly fine |

Not usable: Sonniss bundles and Pixabay (the sounds may not be passed on by themselves), xeno-canto (mostly NC), BBC Sound Effects (NC).

Search in the language of the country, and for the thing itself: "Anfahrt", "partenza", "odjezd", "Makrofon", "Luftpresser". Look at neighbours:
the same type runs in other countries, buses have the same gearboxes, and a parked car has a quieter wiper than any cab.

### Free recordings that are waiting for a vehicle

All of them were measured. Except where it says so, nobody has judged them by ear.

| For | Recording | Licence | What is in it |
| --- | --- | --- | --- |
| Class 245 (stand-in) | [Diesel 757 departs, Slovakia](https://archive.org/details/aporee_64578_74527), Rastislav Gulasa | CC BY 3.0 | Idle, clean run-up from 9 to 21 s. One engine instead of four |
| Diesel, idle | [Diesel 736 waiting, Bratislava](https://archive.org/details/aporee_62076_71438), Rastislav Gulasa | CC BY 3.0 | 4 minutes at several steady speeds |
| Diesel, idle | [Idle, Maribor](https://archive.org/details/aporee_13750_16047), udo noll | CC BY-SA 3.0 | Very even from 63 to 90 s |
| Class 620 (stand-in) | [Japanese railcar KiHa 75](https://commons.wikimedia.org/wiki/File:JR_central_kiha75series_semi_lapid_kiha75_307_kanayama.ogg), Spaceaero2 | CC BY-SA 3.0 | 12 minutes inside, converter and gears |
| Class 620, gearbox | [Bus in Belgrade](https://freesound.org/people/Tomlija/sounds/201652/), Tomlija | CC BY 3.0 | The speed of the engine as a clear saw tooth at every start |
| Inside a coach | [Coach near Modřice](https://archive.org/details/aporee_45997_52265), byewokko | CC BY-SA 3.0 | Uncompressed, even from 185 to 222 s |
| Cab, older electric | [AM 62](https://archive.org/details/aporee_3530_4822) and [AM 66](https://archive.org/details/aporee_3531_4823), fotoralf | CC BY-SA 3.0 | Belgian cabs with joints, motors, a buzzer |

**No free recording was found of** the classes 101, 111, 218, 245 and 620 themselves, a pantograph going up or down, the main switch of a real
locomotive, a German Sifa, a low horn from inside, and a wiper of a locomotive without noise around it. Whoever has one: please send it.

## 3. What a train sounds like

**Electric locomotives.** The whine is the converter, which chops the current for the motors; the motors sing its frequency.

- **Class 193:** one line with many harmonics, see the table in [chapter 7](#7-pitch-and-layers). A kink at 480 Hz appears in three recordings of two
  channels, so it belongs to the locomotive.
- **Class 182 (Taurus):** the famous scale. Measured in two independent recordings: 175, 196, 220, 247, 262, 294, 330, 349, 392, 440, 494, 525 and
  587 Hz, then a steady tone near 600 Hz. One step takes 0.4 s in one recording and 0.7 s in the other, so **it depends on the speed, not on time.**
- **Class 101:** older switches (GTO) with low, audible steps. No source for the steps was found, so it needs a recording.
- Besides: fans, the hum of the transformer, the compressor, the bang of the main switch.

**Diesels.** The engine and the speed of the train are two different things.

- **Class 218:** one large engine and a hydraulic transmission. The engine is loud *before* the train is fast.
- **Class 245:** four engines that run at slightly different speeds and beat against each other.
- **Class 620:** five gears. The engine speed rises, falls at each change and rises again, as in a bus.
- The simulation has no engine speed and no gears yet. They are needed before a diesel can sound right.

**Rolling** is in the game for all vehicles. Twice the speed is about 9 dB louder. Main lines are welded, so an endless clatter would be wrong there:
blows come from switches, crossings and insulated joints, one for each wheelset. For a coach with 2.5 m between the axles at 100 km/h they come
90, 594, 90 and 176 ms apart.

**Load is heard.** Pulling sounds different from rolling. In a real cab ride of a class 193, pulling was 7 to 12 dB(A) louder than rolling at 93 km/h.

What is general (rolling, switches, brakes, horns, doors, wipers, compressor, main switch, warnings) lies in the main repository. **A vehicle only
brings what is special about it,** mostly its motors. To replace a general sound, give a layer the same name, such as `low horn`.

## 4. Choosing a recording

Look at the spectrogram before you cut anything. Good signs, most important first:

1. **The sound stands out.** The lines of the class 193 are 11 to 30 dB above what lies around them. Wipers: 7 dB above the cab was useless, the one
   that was chosen has about 24 dB.
2. **It is long enough and never stops changing by itself:** a start from a stand to as fast as possible, from one place or from the train itself.
   Half a minute is plenty.
3. **Nothing else is in it:** no voices, no music, no announcements, no other train.
4. **Nothing is clipped.** Flat tops cannot be repaired.
5. **No Doppler.** In a train that passes by, the pitch falls by itself, and the game would add its own. Use only what was recorded on the train or beside
   a locomotive that starts.

Quiet is no problem: the recording of the class 193 peaks at -16 dBFS. Compression is rarely one either.

If two recordings show the same pattern at a different pace, it belongs to the vehicle. If only one shows it, it may be the place or the camera.

## 5. Preparing it

Everything is done by a script, so that it can be repeated and corrected. Copy
[`class_193.py`](https://github.com/LetsPlaySimi/weltgleis/blob/main/tools/sounds/class_193.py); its tools are in `kit.py`.

| Step | Why | With |
| --- | --- | --- |
| Cut away what is too low | Wind and handling. 110 Hz for the class 193, whose lowest line is at 200 Hz | `band` |
| Lower single knocks | A knock that is heard twice gives the whole thing away | `knocks` |
| Even out the loudness | Otherwise coming nearer is in the recording. The game sets the loudness | `even` |
| One tone colour for one pitch | Two places with the same pitch have to sound alike, or every joint is heard | `colour` |
| Same level for all | -20 dB RMS; the volume belongs into `sounds.json` | `finish` |

- **Be careful with noise reduction.** It leaves warbling scraps. Lower the noise a little and softly, or not at all. For the wipers, a recording
  without any was better than every cleaned one.
- **Filter tones out of noises.** In a rolling sound that is heard for minutes, a single tone becomes a hum. `lines` and `less_ringing` lower them.
- **WAV for short sounds and for motors, OGG for long noises.** All sounds of a vehicle together have at most 20 MB; the class 193 has 4.3 MB.
- Sounds that come from a place in the world have one channel. Only the cab and the surroundings may have two.

## 6. Holding a speed without a loop

A driver stays at one speed for minutes, but a recorded start passes every speed only once. This was the hardest part.

**What failed:** pieces of 0.14 to 0.2 s, joined every 0.07 to 0.1 s from nearly the same place. The pitch stood still, but the loudness beat 10 and 14
times a second, 17 to 19 dB above its surroundings. Everybody hears that as a loop.

**What works** (`RunPlayer` in the game does it, nothing has to be programmed for a vehicle):

- pieces of 0.7 to 1.6 s, always played forwards,
- from **any** place whose pitch is within about 16 % of the wanted one, read so much faster or slower that the pitch is exact,
- never one of the last three places, and seldom one that was heard a short while ago,
- faded over 0.22 s, at a shift where the waves of both pieces fit.

For that the game needs the **track**: the pitch of the recording every 0.05 s. `class_193.py` measures it and prints it for `sounds.json`. In `use` name only
the seconds that are good.

The longer the run-up, the more places there are for each speed, and the less it repeats.

## 7. Pitch and layers

Two curves are needed, and they come from different recordings: which pitch belongs to which **second** (the track), and which pitch belongs to
which **speed** (`pitch`).

**How to find the speed** in a recording that does not say it: blows of the wheels divided by the distance of the axles, a second line that grows evenly with
the speed, or the speedometer in the picture of a cab ride. For the class 193, from a cab ride:

| Speed | Pitch of the lowest line |
| --- | --- |
| 0 | 200 Hz |
| 6.4 km/h | 480 Hz |
| 14 km/h | 618 Hz |
| 35 km/h | 800 Hz |
| about 45 km/h | the line disappears, so the sound in the game fades out as well |

The recording ends at about 540 Hz, which is reached near 9 km/h. Above that it is read up to 1.5 times faster. That is more than the rule of 16 %. Nobody has
complained about it, but a recording that reaches further would be better.

**Loudness** comes from `effort`, not from the speed: silent when the train rolls without power.

**One recording, several sounds.** The first diesel climbed in every piece and jumped back, although the engine was held. The pitch tracker had followed the whine
of gears and motors, which rises with the speed of the **train**. The engine itself had stopped rising after 14 s. So:

1. Draw the track into the spectrogram and look whether it lies on the lines that you mean.
2. If a second family of lines rises at a different pace, it is a second sound.
3. Follow one, lower the lines of the other to what lies around them, and use only the seconds in which that worked.
4. Give the other one a layer of its own, with its own input.

## 8. The cab

Real recordings from inside are best. Where there are none, the outside recording can be damped **as measured**:

1. Measure how strong each band is inside and outside, in a cab ride of the same kind of locomotive.
2. Lower the noise between the lines of the motor a little.
3. Apply the difference as a smooth filter, at most 5 dB up, and below 300 Hz never up.
4. Add the short echo of a small room.

`cab` in `class_193.py` does this. Turning everything down and cutting the treble is not enough: a cab is dull, but the lines of the motor stay clear in it.
The rumble is missing in such a version, so the game adds a real one from a Belgian cab. What comes from outside is made dull and 16 dB quieter by the game.

More or less damping was hardly heard. Take the measured amount and move on.

## 9. Single sounds

| Sound | What was learned |
| --- | --- |
| **Horn** | It needs its real beginning, then an even middle, then its end: `start` and `use`. German tones are [nominally 370 and 660 Hz](https://de.wikipedia.org/wiki/Makrofon). Measured in recordings: 380 Hz, and 622 Hz outside for a class 628. In a class 185 the high tone is 1.690 times the low one, in others 1.65 to 1.80 |
| **Horn, tone colour** | The harmonics can be filtered to match another recording, here within 2 to 3 dB on average (`harmonics.py`). Making a high horn from a low one was not necessary in the end, and a step of 1.7 would have been far too large for reading it faster |
| **Wipers** | Each wipe is a sound of its own, started by the movement. Several different ones, so that it does not repeat. They are very quiet: about -45 dB in the cab |
| **Doors** | The warning tone is national. A Dutch door with its 2.8 kHz tone is wrong on a German train, its slide is fine. Cut so that the clap comes when the door of the simulation is closed |
| **Compressor** | Start, steady hum, stop with the air that is let go. An old pump with pistons rattles and does not fit a modern locomotive. It runs often, so it has to be quiet |
| **Main switch** | A large breaker of a building and a contactor are good stand-ins |
| **Warnings** (Sifa, PZB) | They must never be missed, so they have a place and a volume of their own. Most of those on the internet are synthesised |
| **Blows of wheels** | 16 to 24 different single blows for each kind, chosen by chance, slightly higher or lower |

A **stand-in** is a real recording of something else. That is fine if it is called a stand-in in the description, and if it says nothing wrong about the vehicle.

## 10. Checking

```bash
dotnet run --project ../weltgleis/tools/Weltgleis.Packs -- check-trains vehicles/my-vehicle
```

Then let a train drive by itself and film it. The film has the sound in it, and nothing has to come out of the loudspeakers:

```bash
godot-mono --audio-driver Dummy --path game --fixed-fps 30 --write-movie drive.avi -- --route <id> --vehicles <folder> \
  --program "0:view=cab;1:cab.combined_lever=1;60:cab.combined_lever=-0.5;100:quit"
```

The film begins with the loading screen, so cut from the end. It is large, several hundred megabytes: delete it when you have converted it.

| Measure | Real recordings | Good | Was bad |
| --- | --- | --- | --- |
| Strongest regular beat of the loudness, 3 to 25 Hz | 4 to 7 dB above its surroundings | 4 to 7 dB | 17 to 19 dB: heard as a loop |
| How much the fine pattern repeats (1 = exactly) | 0.01 to 0.03 while rolling | 0.01 to 0.02 | |
| Change of the tone colour from one half second to the next | about 2 dB | 1.6 to 2.1 dB | |
| Lines of the motor while the speed is held | straight | straight | climbing and jumping back |
| Loudest sample | | no clipping before the limiter | |

Levels in the game, as RMS below full scale at the usual volume, for comparison with a new sound:

| | Outside, 14 to 20 m away | In the cab |
| --- | --- | --- |
| Motor of the class 193, pulling at 8 to 26 km/h | -27 to -30 dB | -24 to -28 dB |
| Rolling at 56 / 120 km/h | -35 / -24 dB | -33 / -25 dB |
| Horn | -19 to -20 dB | -21 to -22 dB |
| Compressor | -32 dB | |
| Wipers | | -42 to -45 dB |

**Giving it to somebody to listen to:** 10 to 40 seconds for each question, same loudness for all versions. Make quiet sounds louder for a telephone and say so,
otherwise nothing is heard. Name what to listen for. Say what has only been measured.

## 11. Verdicts

What the maintainer said after listening, and what follows from it.

| Heard | Verdict | So |
| --- | --- | --- |
| Motor held with short grains | "sounds very obviously strange, like a loop" | [Chapter 6](#6-holding-a-speed-without-a-loop) |
| Motor of the class 193 with long pieces | "sounds perfect" | Keep this preparation and these numbers exactly |
| Diesel, first version | It starts low, rises and jumps back all the time | Two sounds in one recording, [chapter 7](#7-pitch-and-layers) |
| Diesel, new version | No verdict yet | |
| Cab with more and less damping | No real difference | Take what was measured |
| Horns, doors, main switch | Good | |
| Wipers, cleaned from a noisy cab | "sound terrible" | Look for a recording without noise; the wiper of a car was chosen |
| Compressor of an old multiple unit | Was not recognised | A modern one of a tilting train was chosen |
| Horn of the PZB | Good | |

## 12. Mistakes and how to avoid them

| Mistake | What to do |
| --- | --- |
| The track followed the wrong family of lines | Draw it into the spectrogram before using it |
| Short grains from one place | Long pieces from many places |
| Noise reduction until only the sound was left | It was not the sound any more. Take another recording |
| Believing a search result about the licence | Open the page of the author |
| A tone that one rail or one cab has was heard everywhere | Lower single tones in everything that is heard often |
| A sound that is right for its age, but not for the vehicle | Ask what a passenger would expect to hear |
| Everything is equally loud | Compare with the table in chapter 10. Doors and wipers are far quieter than the motor |
| Many stand-ins at once without saying so | Name them, so that somebody with a better recording can help |

## 13. Recording yourself

This closes the largest gaps, because nobody has published our locomotives yet.

- **Device:** a telephone is enough for doors and surroundings, if it records WAV and all noise suppression is off. For motors a small recorder is much
  better, because telephones turn down loud sounds by themselves. **Outdoors it needs a fur windshield.**
- **Set it too quiet rather than too loud.** Say date, vehicle and place at the beginning, then be silent for ten seconds.
- **Record the whole event,** from before it begins until after its end. Do not walk along with the train.
- **Electric locomotive:** beside it, one minute standing, then the whole departure. Several departures are better than one.
- **Multiple unit:** inside, above the motor or engine, from a stand to full speed with all gears, then rolling and braking.
- **Coach:** above the bogie at the end of the coach, without conversations.
- Write down the speed if you can. Then the measuring in chapter 7 is not needed.

Stay where the public may be, and away from the tracks. No conversations of other people, no announcements, no music. Our licences allow commercial use, which
railways often do not permit on their land: ask first, or record from a public path. This is not legal advice.

## 14. Still missing

| Vehicle | Missing | Way there |
| --- | --- | --- |
| Class 193 | Motor above 45 km/h, fans and hum at a standstill | A recording from inside or beside it with little else in it |
| Classes 101, 111 | Everything of their own | Recording or permission. Until then only the general sounds, no stand-in for the motor |
| Classes 218, 245 | Engine | Engine speed in the simulation first, then the stand-in from chapter 2 or a real recording |
| Class 620 | Engines and gears | Engine speed and gears in the simulation first |
| All | Main switch, pantograph, a German Sifa | Recording or permission |

Nothing of this has been tried on a real iPad yet.
