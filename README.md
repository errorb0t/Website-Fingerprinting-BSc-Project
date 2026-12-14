# Effects of Environmental Conditions on Website Fingerprinting Attacks in Low Earth Orbit Satellite Internet

A BSc thesis project at Technical University Dortmund, supervised by Bogdan Cebere and Christian Rossow. [Read the thesis (PDF)](thesis.pdf).

We tested whether weather makes website fingerprinting less effective on Starlink traffic carried over WireGuard or Tor. The short answer is that Starlink and bad weather alone are a poor basis for assuming your browsing is protected.

## What is website fingerprinting?

When you open a website over a VPN, an observer can’t see which website you loaded, or the content of the website. They can still see how much data moves in either direction as requests are sent and elements get loaded. This creates patterns based on the webpage content (the "fingerprint" of website fingerprinting). A classifier can learn those patterns and use them to guess which site you visited. When using a satellite connection like Starlink, there may be interference during the satellite hop (as with any radio waves), for example because of bad weather. We investigated the impacts of the satellite hop on WF performance.

## What we did

- **Developed a threat model for satellite internet.** We distinguished between observers on either side of the satellite hop and between observers who could see both directions of traffic and those who could see only one.
- **Built the collection setup and assembled four datasets.** We coordinated browser automation, packet captures at both ends of the satellite hop, and weather logging near the client. We loaded the landing pages of 100 sites 500 times per site over each of WireGuard and Tor, generating roughly 200,000 packet captures. We processed those captures into traces with packet lengths, directions, and inter-arrival times.
- **Evaluated five classifiers under different observation and weather conditions.** We compared three tree-based models and two neural networks, varied which packet features and traffic directions they could see, and tested how performance changed when the training and test traces came from different weather conditions.

## What the thesis showed

- **Where the observer sat mattered most when they could see only one direction.** In those experiments, captures taken before the satellite hop were easier to classify, especially when the model had to rely on timing without packet lengths.
- **Weather effects depended on what the model could see.** Higher temperatures, stronger winds, and precipitation were associated with lower classification performance, especially in the WireGuard dataset and for tree-based models. Training and testing on traces from different air-pressure conditions also reduced performance.
- **With informative packet lengths and both traffic directions, most of those effects shrank.** Under those conditions, website fingerprinting remained effective despite the satellite hop and the weather variation observed in the study.

The experiment used a quiet connection and a fixed set of landing pages. Everyday browsing adds background traffic and many more possible pages.

## What’s in this repo

- [Traffic collection](src/orchestration/README.md) runs the browsers, captures packets, and records weather.
- [PCAP parsing](src/pcap_parsing/README.md) turns raw captures into feature CSVs and filters the samples.
- [Notebooks](notebooks/README.md) explore how packet timing and sizes varied with weather and generate figures.

The thesis covers the benchmark methodology and results. I’ve left the benchmark implementation out of this repo because most of that code wasn't mine.
