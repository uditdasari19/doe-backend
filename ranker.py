from typing import List
import uuid
from layers.dependencies.python.langchain_core.prompts.chat import ChatPromptTemplate
from llm_utils.gemini import query_gemini_pro_1_5
from llm_config import get_llm


def rank_reports(report1: str, report2: str) -> dict:
    """
    Compare two research reports and score them based on depth, detail and breadth of knowledge.
    Returns scores and reasoning for each dimension.
    """

    comparison_prompt = f"""You are an expert research report evaluator. Please analyze these two research reports carefully and score them on three dimensions:

1. Depth of Analysis (1-10):
- How deeply does the report explore key concepts?
- Are complex ideas thoroughly explained?
- Is there meaningful technical detail?

2. Level of Detail (1-10): 
- How specific and granular is the information?
- Are claims supported with concrete examples?
- Is the coverage comprehensive?

3. Breadth of Knowledge (1-10):
- How wide-ranging is the coverage of the topic?
- Are multiple perspectives and aspects considered?
- Does it connect to related fields/concepts?

For each dimension, provide:
- A numerical score (1-10)
- Brief justification for the score
- Key strengths and weaknesses

Report 1:
{report1}

Report 2: 
{report2}

Please structure your response as JSON with this format:
{{
    "report1": {{
        "depth_score": <score>,
        "depth_reasoning": "<text>",
        "detail_score": <score>, 
        "detail_reasoning": "<text>",
        "breadth_score": <score>,
        "breadth_reasoning": "<text>",
        "total_score": <sum of scores>,
        "overall_assessment": "<text>"
    }},
    "report2": {{
        <same structure as report1>
    }},
    "comparison_summary": "<text comparing the key differences>"
}}
"""

    llm = get_llm(resource_usage_tracker_id=uuid.uuid4())
    result = llm.invoke([{"role": "user", "content": comparison_prompt}])

    # Parse the JSON response
    import json

    try:
        scores = json.loads(result.content)
        return scores
    except json.JSONDecodeError:
        return {"error": "Failed to parse LLM response", "raw_response": result.content}


print(
    rank_reports(
        """
# Unveiling Distant Worlds: Exoplanets in the Habitable Zone and the Search for Life

═══════════════

## Executive Summary

The discovery of exoplanets, planets orbiting stars beyond our Sun, has revolutionized our understanding of planetary systems and ignited the search for life beyond Earth. Of particular interest are exoplanets located within the *habitable zone*, the region around a star where temperatures are just right for liquid water to exist on a planet's surface – a crucial ingredient for life as we know it.  This report delves into the fascinating world of habitable zone exoplanets, exploring what we have learned about these distant worlds, the most promising candidates for potential life, and the ongoing scientific endeavors that are pushing the boundaries of our knowledge.  The quest to find life beyond Earth is no longer science fiction, but a vibrant field of scientific inquiry with the potential for groundbreaking discoveries in the near future.

---

## The Habitable Zone: A Goldilocks Region for Life

### Defining the Habitable Zone

The habitable zone, also known as the "Goldilocks zone," is defined as the orbital region around a star where a planet's surface temperature could allow for the presence of liquid water.  This concept is based on the understanding that liquid water is essential for life as we know it.  However, the habitable zone's location and width depend on several factors, most importantly the star's temperature and luminosity. Hotter, more luminous stars have wider habitable zones farther out, while cooler, dimmer stars have narrower habitable zones closer in.

### Factors Beyond Temperature

While temperature is a crucial factor, habitability is also influenced by:

* **Planet Size and Composition:** Rocky planets similar in size and mass to Earth are considered more likely to be habitable than large gas giants. A suitable atmosphere is also essential for maintaining a stable surface temperature and pressure.
* **Star Type:** The type of star a planet orbits significantly impacts its habitability.
    * **G-type stars (like our Sun):** Provide stable environments but have relatively short lifespans (around 10 billion years).
    * **K-type stars (orange dwarfs):** Cooler and less luminous than G-type stars, they live much longer (15-45 billion years), providing more time for life to evolve.  Their lower UV radiation output is also beneficial.
    * **M-type stars (red dwarfs):** The most common star type in the Milky Way.  M dwarfs have very long lifespans but emit potentially harmful flares and high levels of X-ray and UV radiation, especially in their youth. Their narrow habitable zones also lead to tidal locking, where one side of the planet always faces the star.

### Limitations of the Habitable Zone Concept

It's critical to acknowledge that the habitable zone is a simplified model.  A planet's actual habitability is complex and influenced by numerous factors besides temperature and stellar radiation.  These include the presence and composition of an atmosphere, the planet's rotation rate, the presence of a magnetic field, and the potential for internal heat sources like volcanism.  Furthermore, life beyond Earth may not require water or may thrive in conditions vastly different from those on Earth.

---

## Promising Candidates for Life: A Tour of Habitable Zone Exoplanets

### The TRAPPIST-1 System: A Seven-Planet Wonder

The TRAPPIST-1 system, located about 40 light-years away, is a remarkable discovery.  It consists of seven Earth-sized, rocky planets orbiting an ultra-cool red dwarf star.  Three of these planets (e, f, and g) are within the habitable zone, making them prime candidates for further study. Studies suggest some of these planets may contain substantial amounts of water, potentially in the form of vapor, liquid, or ice.  Early observations by the James Webb Space Telescope (JWST) of TRAPPIST-1b, the innermost planet, found no evidence of a substantial atmosphere, opening new questions about the formation and evolution of planets in such systems.

### Kepler Space Telescope Discoveries: A Bounty of Exoplanets

The Kepler Space Telescope revolutionized exoplanet hunting, discovering thousands of planets. Among these are several promising candidates for potential life, including those listed in Kepler's "Hall of Fame": eight planets less than twice the size of Earth residing within their star's habitable zone.  However, it's important to note these planets orbit smaller, cooler stars than our Sun, raising questions about their suitability for life.

### Other Promising Candidates and Systems

Scientists continue to discover new potentially habitable exoplanets.  "Super-Earths" and mini Neptunes situated within habitable zones are of increasing interest.  Furthermore, studying exoplanet systems around K-type stars is becoming a key focus, as these longer-lived stars may offer more stable environments for life to emerge and evolve.  Systems like Tau Ceti and Kepler-442, which include promising exoplanets orbiting K-type stars, are particularly intriguing.  In addition, discovering another planet in the TOI 700 system similar in size and potential surface water composition to Earth adds another fascinating candidate to the roster.

---

## Tools of Discovery: Telescopes and Techniques

### The Power of JWST

JWST, with its advanced instruments and infrared capabilities, is a game-changer in exoplanet research.  It is capable of:
* **Transit Spectroscopy:** Analyzing the light filtering through an exoplanet's atmosphere as it transits its star, allowing for the identification of atmospheric components.
* **Direct Imaging:** Blocking out the light from a host star to directly image faint exoplanets and study their characteristics.
* **Early Observations:** JWST has already targeted exoplanets like TRAPPIST-1b, and initial findings are shaping our understanding of these distant worlds.

### Other Telescopes and Their Contributions

* **Spitzer Space Telescope:** Contributed significantly to the initial discovery and characterization of planets in the TRAPPIST-1 system.
* **Kepler Space Telescope:** Discovered thousands of exoplanets, significantly expanding our understanding of planet formation and occurrence.
* **Hubble Space Telescope:** Provided valuable data on exoplanet atmospheres, laying the groundwork for JWST.
* **The TESS (Transiting Exoplanet Survey Satellite) Mission:** Continued expanding the exoplanet catalogs with its improved ability to observe cooler, smaller red dwarf stars (M type). 

### Spectroscopy: Decoding the Light from Distant Worlds

Spectroscopy, the study of the interaction of light with matter, is crucial in uncovering the composition and structure of exoplanet atmospheres.  By analyzing the light that has passed through an exoplanet's atmosphere, scientists can identify the fingerprint of various molecules.  JWST's infrared capabilities are particularly useful for this, as many molecules of interest have strong absorption features at these wavelengths.

---


##  Challenges and Future Directions

### The Complexity of Atmospheres

Exoplanet atmospheres are proving more complex and diverse than initially envisioned.  Factors like clouds, haze, and stellar activity can significantly complicate observations.  Interpreting these complexities requires the development of increasingly sophisticated atmospheric models. Studying planets in our own solar system, including Venus and its extreme greenhouse effect, provides valuable context for understanding the wide range of possible atmospheric conditions on exoplanets.

### Searching for "Life as We Don't Know It"

Current research largely focuses on "life as we know it," relying on the detection of familiar markers like water and oxygen.  However, it is crucial to remain open to the possibility of life existing in vastly different forms than we are accustomed to.  Extremophiles on Earth, which thrive in extreme environments like deep-sea vents or hydrothermal pools, provide clear evidence of life's remarkable adaptability, and this knowledge should inform our search for extraterrestrial life.

### Future Missions and Opportunities

The future of exoplanet research is exciting.  Next-generation telescopes are being designed specifically for studying the atmospheres of potentially habitable exoplanets.  These missions will enable even more detailed observations, improving our ability to detect faint biosignatures and assess the true habitability of distant worlds.  Furthermore, projects like the search for technosignatures—evidence of advanced civilizations—add another dimension to our quest to find life beyond Earth.

---


## Conclusion

The search for exoplanets in the habitable zone and the potential for extraterrestrial life exemplifies the spirit of scientific discovery.  From the groundbreaking discoveries made by Kepler to the game-changing capabilities of JWST, our understanding of planetary systems and the potential for life beyond Earth is rapidly advancing.  While many challenges remain, the ongoing research, technological advancements, and collaborative efforts across disciplines hold immense promise.  The next few decades are likely to bring discoveries that will fundamentally reshape our understanding of our place in the universe. While the TRAPPIST-1 system initially offered a promising arena for finding life beyond Earth, recent observations have somewhat dampened expectations.  However, further research using JWST and planned for by other upcoming space telescopes is essential for obtaining a more complete and accurate picture. The search continues, fueled by the timeless question of whether we are alone in the cosmos.  The discovery of another Earth, teeming with life, would be a watershed moment in human history.

                   """,
        """

# Exoplanets in the Habitable Zone: Insights and Promising Candidates for Potential Life

The search for exoplanets—planets orbiting stars outside our solar system—has become one of the most exciting and rapidly advancing fields in astronomy. Since the first confirmed detection of an exoplanet in the 1990s, over 5,000 exoplanets have been identified, with a growing focus on those located in the "habitable zone" of their host stars. The habitable zone is defined as the region around a star where temperatures are suitable for liquid water to exist, a key ingredient for life as we know it. This report provides a detailed overview of what we have learned about exoplanets in the habitable zone, highlights the most promising candidates for potential life, and discusses the implications of recent discoveries.

---

## The Importance of the Habitable Zone

The concept of the habitable zone is central to the search for extraterrestrial life. It is often referred to as the "Goldilocks zone," where conditions are "just right" for liquid water to exist—neither too hot nor too cold. Liquid water is considered essential for life because it serves as a solvent for biochemical reactions, making it a prime target for astrobiological studies ([Knowridge, 2025](https://knowridge.com/2025/01/latest-discoveries-about-exoplanets/)).

However, being in the habitable zone is not sufficient on its own. Other factors, such as the planet's atmosphere, magnetic field, and geological activity, also play critical roles in determining its habitability. For instance, an atmosphere can trap heat, protect against harmful radiation, and provide essential gases like oxygen and carbon dioxide. Recent advancements in telescope technology, such as the James Webb Space Telescope (JWST), have enabled scientists to analyze the atmospheres of exoplanets, providing new insights into their potential to support life ([Knowridge, 2025](https://knowridge.com/2025/01/latest-discoveries-about-exoplanets/)).

---

## Key Discoveries and Insights

### 1. **TRAPPIST-1 System**
One of the most intriguing discoveries in recent years is the TRAPPIST-1 system, located approximately 40 light-years away in the constellation Aquarius. This system contains seven Earth-sized planets, three of which—TRAPPIST-1e, TRAPPIST-1f, and TRAPPIST-1g—are situated in the habitable zone of their host star, a cool red dwarf ([Universe Today, 2023](https://www.universetoday.com/170140/one-of-the-most-interesting-exoplanets-just-got-even-more-interesting/)).

The TRAPPIST-1 planets were first identified in 2017 using data from NASA's Kepler and Spitzer Space Telescopes. These planets are particularly interesting because they are rocky and relatively close to Earth, making them ideal candidates for further study. Recent research suggests that some of these planets might have large reservoirs of subsurface water, which could enhance their habitability ([Universe Today, 2023](https://www.universetoday.com/170140/one-of-the-most-interesting-exoplanets-just-got-even-more-interesting/)).

### 2. **LHS 475 b**
In 2023, the James Webb Space Telescope confirmed the existence of LHS 475 b, a rocky, Earth-sized exoplanet located 41 light-years away in the constellation Octans. This planet is almost identical in size to Earth, with a diameter that is 99% of Earth's. Although LHS 475 b orbits very close to its red dwarf star—completing one orbit in just two days—researchers are investigating whether it has an atmosphere, a key factor in determining its habitability ([SpaceNews, 2023](https://spacenews.com/webb-space-telescope-confirms-its-first-exoplanet/)).

The confirmation of LHS 475 b demonstrates the capabilities of the JWST in detecting and studying Earth-sized exoplanets. Future observations will focus on determining whether the planet has an atmosphere and, if so, what its composition might be ([SpaceNews, 2023](https://spacenews.com/webb-space-telescope-confirms-its-first-exoplanet/)).

### 3. **Wolf 1069 b**
Wolf 1069 b is another promising candidate for habitability. Located only 31 light-years away, this Earth-sized exoplanet resides in the habitable zone of its host star, a very low-mass red dwarf. Wolf 1069 b's density is similar to Earth's, and scientists consider it one of the most likely exoplanets to have liquid water on its surface. Its proximity to Earth makes it an ideal target for future observations aimed at detecting biosignatures ([EarthSky, 2025](https://earthsky.org/space/earth-size-exoplanet-wolf-1069-b-potentially-habitable/)).

### 4. **F-Type Star Systems**
Recent studies have expanded the search for habitable worlds to include planets orbiting F-type stars, which are hotter and more massive than our Sun. Although F-type stars have shorter lifespans, researchers have identified 18 planets in these systems that spend at least part of their orbit within the habitable zone. These findings challenge previous assumptions that F-type stars are too short-lived to host life-bearing planets and open new possibilities for the search for extraterrestrial life ([The Debrief, 2025](https://thedebrief.org/new-study-reveals-surprising-potential-for-life-around-f-type-stars-expanding-hope-for-habitable-exoplanets/)).

### 5. **Red Dwarf Stars and Tidal Forces**
Red dwarf stars, which are the most common type of star in the galaxy, are prime targets for finding potentially habitable worlds due to their abundance. However, a recent study found that two-thirds of planets around red dwarfs are likely sterilized by extreme tidal forces. Nevertheless, one-third of these planets could maintain conditions suitable for liquid water, making them compelling targets for further research ([Sci.News, 2023](https://www.sci.news/astronomy/red-dwarf-exoplanet-habitability-11956.html)).

---

## Expanding the Definition of Habitability

The definition of what makes a planet habitable is evolving as scientists discover new types of exoplanets. For example:

- **Hycean Worlds**: These are planets covered in oceans under thick hydrogen-rich atmospheres. Although their conditions differ significantly from Earth's, they could potentially support microbial life ([Knowridge, 2025](https://knowridge.com/2025/01/latest-discoveries-about-exoplanets/)).
  
- **Rogue Planets**: These are planets that float through space without a host star. Some researchers theorize that rogue planets might have subsurface oceans heated by their internal energy, providing a potential habitat for life ([Knowridge, 2025](https://knowridge.com/2025/01/latest-discoveries-about-exoplanets/)).

---

## Challenges and Future Directions

While significant progress has been made in identifying potentially habitable exoplanets, several challenges remain:

1. **Atmospheric Analysis**: Determining the composition of exoplanet atmospheres is critical for assessing their habitability. Instruments like the JWST are beginning to provide this data, but more advanced technologies are needed for detailed analysis ([SpaceNews, 2023](https://spacenews.com/webb-space-telescope-confirms-its-first-exoplanet/)).

2. **Biosignature Detection**: Detecting signs of life, such as oxygen or methane, in exoplanet atmospheres is a major goal of astrobiology. However, this will likely require another decade of technological advancements ([EarthSky, 2025](https://earthsky.org/space/earth-size-exoplanet-wolf-1069-b-potentially-habitable/)).

3. **Understanding Host Stars**: The characteristics of host stars, such as their radiation levels and lifespan, significantly impact the habitability of their planets. Expanding the search to include a wider variety of stars, such as F-type and red dwarfs, is an important step forward ([The Debrief, 2025](https://thedebrief.org/new-study-reveals-surprising-potential-for-life-around-f-type-stars-expanding-hope-for-habitable-exoplanets/)).

---

## Conclusion

The search for exoplanets in the habitable zone has yielded remarkable discoveries, from the TRAPPIST-1 system to Wolf 1069 b and beyond. These findings not only enhance our understanding of planetary systems but also bring us closer to answering the age-old question of whether life exists beyond Earth. While challenges remain, advances in technology and a broader definition of habitability are paving the way for future breakthroughs. The next decade promises to be an exciting time for exoplanet research, as scientists continue to refine their methods and explore new frontiers in the search for life.
""",
    )
)
