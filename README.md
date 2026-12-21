# Hot in Here V2

**Click a U.S. state, choose two years, and see how its highs and lows changed. Then explore what happened to the global climate over the same period.**

**[Download the demo video (MP4, 1:29)](https://github.com/pborin/Hot-in-Here-V2/raw/main/media/Hot-in-Here-V2-Demo.mp4)** · [View file on GitHub](media/Hot-in-Here-V2-Demo.mp4)

In this silent walkthrough, I select South Dakota, try an invalid year, and compare 1990 with 2022. I then explore the four maps, zoom in on the high and low charts, and check the worldwide climate report.

[Try it locally](#try-it-locally) · [Python and Jupyter instructions](GUIDE.md) · [Data and methods](SOURCES.md) · [My 2024 project](https://github.com/pborin/USA_Temperature)

![Preview of the V2 state selector with all 50 state abbreviations and insets for Alaska and Hawaii](data/selector.svg)

*This preview shows the same [Natural Earth map](data/selector.svg) used in the app. Open [index.html](index.html) locally to click a state or its abbreviation.*

[Browser code](index.html) · [Python script](Final_Project.py) · [Jupyter notebook](Hot_in_Here_Climate.ipynb) · [Map data and reuse terms](https://www.naturalearthdata.com/about/terms-of-use/)

## The project I wanted to finish

In 2024, I built Hot in Here for my Computer Science I class at Augustana University. I collected and cleaned public temperature data and wrote Python code to compare years. My favorite part was figuring out how a click on a picture of the United States could tell Python which state someone wanted to explore.

I remember getting it to work once. When I came back to the project, I couldn't get the maps to load. One line explained a lot. My code was looking for a file inside my own Downloads folder. How was someone else supposed to run it?

I decided to revisit [the original project](https://github.com/pborin/USA_Temperature) with ChatGPT and see how far I could take the idea.

## Try it locally

1. Open [index.html](index.html) on GitHub and choose **Download raw file**. This single file includes the map, temperature data and JavaScript.
2. Open the downloaded HTML file in a browser. The interactive state selector uses the shape of each state, so you can click anywhere inside it.
3. Click **South Dakota**, enter **2001** and **2023**, and choose **Compare temperatures**.

In that example, the lowest monthly average low rose **8.4°F**, while the highest monthly average high fell **3.1°F**. Having both series on one vertical scale made it hard for me to see how differently they moved.

![South Dakota highs and lows on separate scales, with 2001 and 2023 highlighted](comparison.png)

Each year contributes two values from twelve months of statewide data. These are monthly averages, so the chart cannot tell you the hottest or coldest single day. Two years alone also can't establish a climate trend.

## What I changed

| What I ran into | How V2 handles it |
| --- | --- |
| The CSV and shapefile paths only worked on my computer. | The HTML and notebook each contain their own data. The Python script finds files relative to itself. |
| My original selector used distances from capital stars. A click near a border could select the wrong state. | Each state shape and abbreviation sends its postal code directly. There is also a keyboard option. |
| A working chart could still skip the user input I wanted to practice in CS I. | The program asks for two years, checks them against the state's available data and lets you correct mistakes or run another comparison. |
| Highs and lows looked almost flat together. | Separate charts show yearly values and five-year averages. You can zoom in or switch back to my combined view. |
| It was hard to compare maps between years. | Four labeled maps use one temperature scale, with colder values in blue and warmer values in red. |
| I wanted to know what else was changing worldwide. | A report compares seven climate indicators, checks for records between the years and looks up related publications through Crossref. |

## What I learned from coding with AI

What surprised me most about working with ChatGPT was how much I relied on what I had learned **before I started using AI**. I don’t think ChatGPT would have built this version on its own. Some of the most important parts of the project were things I knew to look for because I had struggled with them back in CS I.

At one point, the code ran and gave me a perfectly good graph of Minnesota. The problem was that I had never picked Minnesota.

I remembered writing the functions that took a mouse click, matched it to a state and passed that state to the plotting function. That gave me a place to start. I pulled up my old code and screenshots and showed ChatGPT where the program was supposed to wait for a click. I also explained how the loop should give someone another chance to enter a valid year. Then I could run it again, pick a different state and deliberately mistype a year to see whether the fixes worked.

ChatGPT helped me work through errors faster and take the project further than I had in 2024. Once the maps worked, I could spend more time on questions like why the highs and lows looked almost flat together and what would make those changes easier to see.

Like any tool, AI takes practice to use well. For me, a big part of that was knowing which section of code needed attention, explaining what I wanted to change and checking the result for myself. Those were skills I had already started building in my first computer science class.

## Data and credits

The original state file covers complete years through 2023. The contiguous states start in 1895, Alaska in 1925 and Hawaii in 1991. The selector and maps use public-domain [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) boundaries. [Sources and calculations](SOURCES.md) lists the dataset details and limitations, including the missing original download citation for my class file.

The calculations work offline. The optional publication lookup sends the two years and climate search terms to Crossref. It requires internet access and no account. The report uses the bundled measurements. ChatGPT helped develop the software and is not required to run it.

**Pedro da Rocha Borin** · Original CS I project, 2024 · V2, 2026

https://github.com/user-attachments/assets/a81d8a59-e81d-464d-a219-025dee945e15


