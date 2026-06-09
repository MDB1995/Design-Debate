import os
import PyPDF2

# Internal Knowledge Base 
INTERNAL_KNOWLEDGE = [
    # SUSTAINABILITY & ENERGY
    {
        "source": "BREEAM International 2016",
        "tags": ["sustainability", "energy", "certification", "restaurant", "hotel", "office", "school", "housing"],
        "content": """BREEAM (Building Research Establishment Environmental Assessment Method) evaluates buildings across 
        energy, health, transport, materials, waste, water, land use, pollution, and management categories. 
        A BREEAM Excellent rating requires a score above 70%. Energy performance is the highest weighted category. 
        Key requirements include: sub-metering of energy uses, renewable energy systems, high-efficiency HVAC, 
        low U-values for building envelope (walls <0.25 W/m²K, roof <0.15 W/m²K, glazing <1.6 W/m²K), 
        air permeability below 3 m³/h.m² at 50Pa, and daylight factor above 2% in occupied spaces."""
    },
    {
        "source": "DGNB System Denmark 2023",
        "tags": ["sustainability", "certification", "denmark", "restaurant", "hotel", "housing", "school"],
        "content": """DGNB (Deutsche Gesellschaft für Nachhaltiges Bauen) is the dominant green building certification 
        in Denmark and Scandinavia. It evaluates environmental quality, economic quality, sociocultural quality, 
        technical quality, process quality, and site quality. DGNB Gold requires 65%+ overall score. 
        Life Cycle Assessment (LCA) is mandatory — buildings must calculate embodied carbon over 50-year lifespan. 
        Global Warming Potential (GWP) targets: <3.5 kg CO2eq/m²/year for residential, <5.0 for commercial. 
        Circular economy principles are rewarded: reusable materials, disassembly design, recycled content."""
    },
    {
        "source": "EU Energy Performance of Buildings Directive (EPBD) 2024",
        "tags": ["energy", "sustainability", "regulations", "denmark", "eu"],
        "content": """The revised EPBD 2024 requires all new buildings to be Zero Emission Buildings (ZEB) from 2028. 
        ZEB definition: nearly zero or fully zero operational greenhouse gas emissions and very low primary energy demand. 
        Primary energy demand must be expressed in kWh/m²/year. Solar-ready infrastructure mandatory for new buildings. 
        Building automation and control systems (BACS) required for non-residential buildings above 290 kW. 
        Denmark's BR18 building regulation implements EPBD: energy frame for commercial buildings is 41 + 1000/A kWh/m²/year 
        where A is heated floor area. Heat pumps, district heating connections, and PV panels are primary compliance routes."""
    },
    {
        "source": "Danish Building Regulation BR18",
        "tags": ["regulations", "denmark", "energy", "structural", "fire", "accessibility"],
        "content": """BR18 is the primary Danish building regulation governing all construction. Key requirements:
        Energy: Commercial buildings energy frame = 41 + 1000/A kWh/m²/year. Residential = 30 + 1000/A kWh/m²/year.
        Thermal comfort: Indoor temperature must stay between 20-26°C for >98% of occupied hours.
        Daylight: Minimum daylight factor 2% in habitable rooms, window area minimum 10% of floor area.
        Accessibility: All public buildings must comply with DS 3028 accessibility standard — ramps max 1:20, 
        door widths minimum 0.87m, accessible toilets, tactile guidance systems.
        Fire: Escape routes within 25m of any point in open plan, fire resistance REI 60 for load-bearing structures,
        automatic sprinkler systems required for buildings over 1000m².
        Acoustics: Maximum noise level from external sources 33 dB(A) in bedrooms, 38 dB(A) in living areas."""
    },

    # STRUCTURAL & CIVIL ENGINEERING
    {
        "source": "Eurocode 0-8 Structural Design Standards",
        "tags": ["structural", "civil", "engineering", "foundation", "materials"],
        "content": """Eurocodes are the European structural design standards mandatory in Denmark.
        Eurocode 0 (EN 1990): Basis of structural design — reliability, limit states, load combinations.
        Eurocode 1 (EN 1991): Actions on structures — dead loads, live loads (restaurants: 3.0-5.0 kN/m², 
        offices: 2.5-3.0 kN/m², schools: 3.0 kN/m²), wind loads, snow loads (Denmark: 0.9 kN/m² ground snow).
        Eurocode 2 (EN 1992): Concrete design — minimum cover 25mm for interior, 35mm for exterior exposure.
        Eurocode 3 (EN 1993): Steel design — buckling, connections, fatigue.
        Eurocode 7 (EN 1997): Geotechnical design — foundation bearing capacity, settlement analysis.
        Waterfront foundations require special attention: pile foundations typically needed in Copenhagen 
        harbour area due to soft marine clay (undrained shear strength often <20 kPa in upper layers)."""
    },
    {
        "source": "MEP Systems Guidelines for Commercial Buildings",
        "tags": ["civil", "engineering", "MEP", "plumbing", "electrical", "HVAC", "restaurant", "hotel"],
        "content": """Mechanical, Electrical and Plumbing (MEP) systems guidelines for commercial buildings:
        HVAC: Commercial kitchens require 30-60 air changes per hour (ACH) for ventilation. 
        Dining areas: 8-12 ACH. Hotel rooms: 6 ACH. Classrooms: 4-6 ACH.
        Kitchen exhaust: Grease filters, UV treatment systems, dedicated exhaust shafts with fire dampers.
        Plumbing: Hot water demand for restaurants: 4-8 litres per cover per meal. 
        Grease interceptors mandatory for commercial kitchens — minimum 750L capacity.
        Electrical: Restaurants require 150-200 W/m² connected load. Emergency lighting required in all escape routes.
        Pipe materials: Copper or stainless steel for potable water, HDPE for drainage below ground.
        Waterfront buildings: Corrosion protection critical — marine-grade stainless steel for exposed elements."""
    },

    # WELLBEING & HEALTH
    {
        "source": "WELL Building Standard v2",
        "tags": ["wellbeing", "health", "daylight", "air quality", "acoustics", "restaurant", "office", "school"],
        "content": """WELL Building Standard v2 evaluates buildings across 10 concepts: Air, Water, Nourishment, 
        Light, Movement, Thermal Comfort, Sound, Materials, Mind, Community.
        Air: PM2.5 <12 μg/m³ annual mean, CO2 <1100 ppm in occupied spaces, TVOC <500 μg/m³.
        Light: Minimum 300 lux at workplane for offices, 500 lux for kitchens, 200 lux for dining.
        Circadian lighting: Melanopic Equivalent Daylight Illuminance (MEDI) >250 lux at eye level between 9am-1pm.
        Sound: Background noise <35 dB(A) in offices, <40 dB(A) in restaurants. Reverberation time <0.6s in offices.
        Thermal: Operative temperature 20-24°C in winter, 23-26°C in summer. Radiant temperature asymmetry <10°C.
        Materials: Restriction on Red List chemicals — no formaldehyde, phthalates, or halogenated flame retardants."""
    },
    {
        "source": "EN 16798 Indoor Environmental Quality Standard",
        "tags": ["wellbeing", "indoor environment", "ventilation", "thermal comfort"],
        "content": """EN 16798-1:2019 sets indoor environmental quality requirements for energy performance of buildings.
        Category I (highest): For sensitive occupants — <6% dissatisfied with thermal environment.
        Category II (normal): <10% dissatisfied — standard for most commercial buildings.
        Thermal comfort: Operative temperature Category II: 20.0-24.5°C winter, 23.5-25.5°C summer.
        Ventilation rates: Offices 10 L/s per person + 1 L/s/m² for emissions. 
        Restaurants: 15-20 L/s per person in dining areas. Kitchens: 20-30 L/s per person minimum.
        CO2 concentration: Category II limit 800 ppm above outdoor level (typically ~1200 ppm total).
        Daylight: Useful Daylight Illuminance (UDI) 100-3000 lux target for >50% of occupied hours."""
    },
    {
        "source": "Biophilic Design Guidelines",
        "tags": ["wellbeing", "design", "health", "restaurant", "hotel", "office", "school", "housing"],
        "content": """Biophilic design connects occupants to nature through direct and indirect nature experiences.
        Direct nature: Living walls, indoor plants (1 plant per 9m² improves air quality), water features, 
        natural daylight, natural ventilation, views to nature (within 8m of window for 90% of occupants target).
        Indirect nature: Natural materials (timber, stone, cork), natural patterns and forms, 
        nature-inspired colours (earth tones, greens, blues), fractal patterns in surfaces.
        Evidence base: Biophilic design reduces stress (cortisol reduction 13%), improves cognitive function 26%, 
        reduces recovery time in healthcare settings 8.5%. Restaurant customers stay 18% longer in biophilic environments.
        Specific applications: Timber acoustic panels, moss walls, skylights, indoor trees in atria."""
    },

    # PROJECT TYPE SPECIFIC
    {
        "source": "Restaurant Design Standards",
        "tags": ["restaurant", "kitchen", "dining", "fire", "accessibility", "acoustic"],
        "content": """Restaurant design standards and best practices:
        Space allocation: Kitchen 30-40% of total area, dining 50-60%, support/toilets 10-15%.
        Kitchen: Minimum 0.5m² per cover for kitchen area. HACCP food safety compliance mandatory.
        Separate flow paths for food, waste, staff, and customers. Hot and cold zones separation.
        Dining: 1.2-1.5m² per cover for casual dining, 1.5-2.0m² for fine dining.
        Table spacing: Minimum 450mm between occupied chairs at adjacent tables.
        Acoustic: Reverberation time target 0.6-0.8s for restaurant ambience. 
        Background noise target 40-45 dB(A) — too quiet is uncomfortable in restaurants.
        Rooftop terraces: Wind protection essential above 3rd floor — screens or glass balustrades.
        Noise from rooftop: Maximum 5 dB(A) above background level at nearest residential facade."""
    },
    {
        "source": "Senior Housing Design Guidelines",
        "tags": ["senior housing", "housing", "accessibility", "wellbeing", "safety"],
        "content": """Senior housing design requires enhanced accessibility and safety standards beyond standard BR18.
        Circulation: Corridor width minimum 1.5m for wheelchair passing. Turning circle 1.5m diameter in all rooms.
        Flooring: Non-slip surfaces throughout (R11 rating minimum), no level changes, maximum 3mm thresholds.
        Bathroom: Wet room design preferred, grab rails at 850mm height, fold-down shower seat, emergency pull cord.
        Lighting: Higher illuminance levels — 500 lux in kitchens, 300 lux in living areas (double standard levels).
        Glare control critical — older eyes more sensitive. Colour contrast at all changes of level.
        Acoustic: Sound insulation between units minimum Rw 55 dB. Impact noise maximum Lnw 48 dB.
        Community spaces: Essential for mental health — shared gardens, communal dining, activity rooms.
        Technology: Emergency call systems, smart home integration, telehealth infrastructure."""
    },
    {
        "source": "School Design Standards",
        "tags": ["school", "education", "acoustic", "daylight", "ventilation", "safety"],
        "content": """School building design standards:
        Classroom size: Minimum 55m² for 30 students (1.8m² per student net). 
        Daylight: Daylight factor minimum 3% in classrooms, windows on two sides preferred to reduce glare.
        Acoustics critical: Background noise maximum 35 dB(A), reverberation time 0.4-0.6s in classrooms.
        Poor acoustics reduces learning comprehension by 15-30%.
        Ventilation: CO2 must stay below 1000 ppm — mechanical ventilation with heat recovery recommended.
        Natural ventilation alone insufficient in urban Danish climate for year-round comfort.
        Safety: Single controlled entry point, clear sightlines from reception to all entrances.
        Outdoor spaces: Minimum 10m² outdoor space per student. Shade structures essential.
        Flexibility: Movable walls between classrooms, varied learning spaces (collaborative, quiet, maker spaces)."""
    },
    {
        "source": "Hotel Design Standards",
        "tags": ["hotel", "hospitality", "acoustic", "thermal", "fire", "accessibility"],
        "content": """Hotel design standards and requirements:
        Room sizes: Budget hotel minimum 20m², 3-star 25-30m², 4-star 30-40m², 5-star 40m²+.
        Acoustic privacy: Sound insulation between rooms minimum Rw 52 dB (4-star: 55 dB).
        Impact noise: Maximum Lnw 50 dB. Corridor noise: Maximum 30 dB(A) in rooms.
        Thermal: Individual room temperature control mandatory. Range 18-28°C.
        Fire: Sprinkler system mandatory in Denmark for hotels above 1000m². 
        Fire compartmentation: Maximum 600m² per compartment. Smoke detection in all rooms.
        Escape: Maximum 30m travel distance to stair in corridors.
        Accessibility: Minimum 5% of rooms (minimum 1) fully wheelchair accessible.
        Wet areas: Waterproofing to walls minimum 200mm above shower tray, 100mm elsewhere."""
    },
    {
        "source": "Housing Complex Design Standards",
        "tags": ["housing", "residential", "daylight", "acoustic", "energy", "accessibility"],
        "content": """Residential housing complex design standards:
        Unit sizes: Danish standard — 1-bed minimum 45m², 2-bed 65m², 3-bed 85m², family 95m²+.
        Daylight: Minimum daylight factor 2% in living rooms and bedrooms. 
        Sunlight: Living rooms should receive direct sunlight minimum 1.5 hours on March 21st.
        Acoustic: Airborne sound insulation Rw minimum 55 dB between units.
        Impact noise: Maximum Lnw 53 dB between floors. Staircase noise maximum Lnw 60 dB.
        Private outdoor space: Every unit should have balcony, terrace or garden access.
        Communal spaces: Shared laundry, bicycle storage (1.5 spaces per unit), waste sorting facilities.
        Energy: Danish residential energy frame = 30 + 1000/A kWh/m²/year.
        Low-energy class: 20 + 1000/A kWh/m²/year — increasingly required by municipalities."""
    }
]

# Uploaded Document Store
uploaded_store = []

# PDF Processing
def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

def add_document(pdf_path: str, document_name: str):
    text = extract_text_from_pdf(pdf_path)
    words = text.split()
    chunks = []
    for i in range(0, len(words), 500):
        chunk = " ".join(words[i:i+500])
        uploaded_store.append({
            "source": document_name,
            "tags": [],
            "content": chunk
        })
        chunks.append(chunk)
    return len(chunks)

def get_document_list() -> list:
    sources = list(set([chunk["source"] for chunk in uploaded_store]))
    return sources

def clear_documents():
    global uploaded_store
    uploaded_store = []

# Retrieval
def retrieve_relevant_context(query: str, project_type: str = "", top_k: int = 4) -> str:
    query_words = set(query.lower().split())
    project_words = set(project_type.lower().split())
    all_query_words = query_words | project_words

    all_chunks = INTERNAL_KNOWLEDGE + uploaded_store
    scored = []

    for chunk in all_chunks:
        content_words = set(chunk["content"].lower().split())
        tag_words = set(" ".join(chunk.get("tags", [])).lower().split())
        
        content_overlap = len(all_query_words & content_words)
        tag_overlap = len(all_query_words & tag_words) * 3  # tags weighted higher
        score = content_overlap + tag_overlap
        scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = scored[:top_k]

    if not top_chunks or top_chunks[0][0] == 0:
        return "No relevant standards found."

    context = "RELEVANT STANDARDS & GUIDELINES:\n\n"
    for score, chunk in top_chunks:
        context += f"[{chunk['source']}]\n{chunk['content']}\n\n"

    return context