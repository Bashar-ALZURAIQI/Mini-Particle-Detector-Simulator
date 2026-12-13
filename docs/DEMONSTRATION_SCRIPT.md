# Three-minute dashboard demonstration

Launch the dashboard using the project README. Use a fresh session at desktop width, silence notifications and check the microphone. Rehearse the download once and keep personal folders out of frame. Read only the blockquotes. Pause briefly at each page change.

## 00:00–00:20 · Overview

Start on **Overview** and show the project title.

> I’m Bashar Alzuriqi. For the Engineering Career Launch Program, I built the Mini Particle Detector Simulator to answer a practical question. Can I make signal selection faster while keeping exactly the same decision for every reading?

## 00:20–00:45 · Signal Lab

Open **Signal Lab**. Point to **Proposed rule** and the two thresholds.

> Each signal has an intensity and a noise value. Both are independent random integers from zero through one hundred. The default rule accepts intensity of at least seventy and noise below twenty. So seventy with nineteen passes. Raise the noise by just one and that same signal fails.

## 00:45–01:15 · Run the default simulation

Click **10,000** under **Quick sizes**. Check seed 42, minimum 70 and maximum 20. Click **Run Simulation**. Show **Last completed simulation**.

> I’ll choose ten thousand readings and keep the seed at forty-two. That lets me regenerate the same arrays with these settings and software versions. When I run the simulation, a Python loop and a NumPy classifier both process those arrays. Here we have 621 accepted signals and 9,379 rejected, giving an acceptance rate of 6.21 percent.

## 01:15–01:45 · Signal Analysis

Click **Inspect signals and charts**. Show the exact-match badge, scatter plot and full counts. Scroll to **Signal preview** and click **Accepted**.

> Equal totals could still hide mistakes. Two methods could disagree about which signals passed. This badge confirms that the two Boolean masks match at every position. Here the accepted points fall in the lower right. The scatter plot shows a repeatable sample of three thousand readings. The bars count the full dataset. I can also inspect individual accepted rows.

## 01:45–02:20 · Performance Benchmark

Open **Performance Benchmark**. Keep **Published baseline — December 13, 2026** selected. Show the million-signal row and speedup plot. Do not start a live run.

> These are published measurements from the recorded machine. Each method ran fifteen times at each of four sizes after three warm-ups. The timer covers classification alone. At one million signals, the Python median was about 119 milliseconds. NumPy took about half a millisecond. Dividing the medians gives roughly 240 times the speed. The largest ratio actually occurred at one hundred thousand signals. Other computers can give different results.

## 02:20–02:45 · Experiment Results

Open **Experiment Results**. Under **Completed simulation**, click **Prepare downloads** and then **Download complete ZIP**. Keep the browser on the results page.

> I’ll save the simulation as a ZIP. It contains the readings, decisions, settings and figures. The manifest lists file checksums so I can detect changes. Replay goes further by regenerating the seeded signals and checking every decision. Repeating the benchmark would produce fresh timings.

## 02:45–03:00 · About & Methodology

Open **About & Methodology** and pause on the scope statement.

> All 144 tests passed. These synthetic signals teach computing without modeling detector physics. On this machine, NumPy reduced classification time at every tested size and preserved every decision.
