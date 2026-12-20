# Hot in Here V2

**Click a U.S. state, choose two years, and see how its highs and lows changed. Then explore what happened to the global climate over the same period.**

[Try it locally](#try-it-locally) · [Python and Jupyter instructions](GUIDE.md) · [Data and methods](SOURCES.md) · [My 2024 project](https://github.com/pborin/USA_Temperature)

## The project I wanted to finish

In 2024, I built Hot in Here for my Computer Science I class at Augustana University. I collected and cleaned public temperature data and wrote Python code to compare years. My favorite part was figuring out how a click on a picture of the United States could tell Python which state someone wanted to explore.

I remember getting it to work once. When I came back to the project, I couldn't get the maps to load. One line explained a lot. My code was looking for a file inside my own Downloads folder. How was someone else supposed to run it?

I decided to revisit [the original project](https://github.com/pborin/USA_Temperature) with ChatGPT and see how far I could take the idea.

## Try it locally

1. Download the repository using **Code → Download ZIP** and extract it.
2. Open **index.html** in your browser. You can also share that file on its own.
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

At one point I had a graph that worked, but it kept showing Minnesota. The state selector and the questions about years were missing. Those were two of the reasons I wrote the project in the first place.

I went back to my old functions and screenshots to explain the interaction I wanted. ChatGPT helped me trace errors, rewrite parts of the Python code, build the browser version and test the results. I kept coming back to concrete questions. Did clicking a state actually change the calculation? Could I fix a mistyped year without starting over? Would a classmate be able to open it?

That experience changed how I think about debugging with AI. I got the most out of it when I could describe what success looked like and give it a case where the code fell short.

## Data and credits

The original state file covers complete years through 2023. The contiguous states start in 1895, Alaska in 1925 and Hawaii in 1991. The selector and maps use public-domain [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) boundaries. [Sources and calculations](SOURCES.md) lists the dataset details and limitations, including the missing original download citation for my class file.

The calculations work offline. The optional publication lookup sends the two years and climate search terms to Crossref. It requires internet access and no account. The report uses the bundled measurements. ChatGPT helped develop the software and is not required to run it.

**Pedro da Rocha Borin** · Original CS I project, 2024 · V2, 2026
