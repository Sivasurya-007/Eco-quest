import sqlite3

conn = sqlite3.connect('eco_quest.db')
c = conn.cursor()

# Delete all existing questions
c.execute('DELETE FROM questions')

# Insert 10 unique questions for each module
questions = [
    # Climate Change (module_id = 1)
    (1, 'What is the main cause of climate change?', 'Natural disasters', 'Human activities', 'Solar radiation', 'Ocean currents', 'B'),
    (1, 'Which gas contributes most to global warming?', 'Oxygen', 'Nitrogen', 'Carbon dioxide', 'Hydrogen', 'C'),
    (1, 'What is the Paris Agreement about?', 'Trade', 'Climate action', 'Space exploration', 'Ocean protection', 'B'),
    (1, 'What is the greenhouse effect?', 'Growing plants', 'Trapping heat in atmosphere', 'Building greenhouses', 'Cooling Earth', 'B'),
    (1, 'Which sector produces the most CO2 emissions?', 'Agriculture', 'Energy production', 'Tourism', 'Education', 'B'),
    (1, 'What is global warming?', 'Increase in Earth temperature', 'Decrease in temperature', 'Stable temperature', 'Random temperature', 'A'),
    (1, 'Which is a renewable energy source?', 'Coal', 'Oil', 'Solar', 'Natural gas', 'C'),
    (1, 'What causes sea level rise?', 'Melting ice caps', 'More fish', 'Ocean currents', 'Tides', 'A'),
    (1, 'What is carbon footprint?', 'Shoe size', 'CO2 emissions produced', 'Walking distance', 'Tree count', 'B'),
    (1, 'Which gas is NOT a greenhouse gas?', 'Methane', 'CO2', 'Nitrogen', 'Water vapor', 'C'),
    
    # Waste Management (module_id = 2)
    (2, 'What are the 3 Rs of waste management?', 'Read, Write, Recite', 'Reduce, Reuse, Recycle', 'Run, Rest, Repeat', 'Rise, Reach, Return', 'B'),
    (2, 'How long does plastic take to decompose?', '1 year', '10 years', '100 years', '450+ years', 'D'),
    (2, 'What is composting?', 'Burning waste', 'Organic waste decomposition', 'Plastic recycling', 'Metal melting', 'B'),
    (2, 'Which waste is biodegradable?', 'Plastic bags', 'Glass bottles', 'Food scraps', 'Metal cans', 'C'),
    (2, 'What color bin is for recyclables?', 'Red', 'Blue', 'Black', 'Yellow', 'B'),
    (2, 'What is e-waste?', 'Energy waste', 'Electronic waste', 'Edible waste', 'Empty waste', 'B'),
    (2, 'Which material is easiest to recycle?', 'Plastic', 'Aluminum', 'Rubber', 'Ceramic', 'B'),
    (2, 'What is landfill?', 'Waste disposal site', 'Farm land', 'Forest area', 'Water body', 'A'),
    (2, 'Which is NOT recyclable?', 'Paper', 'Glass', 'Styrofoam', 'Cardboard', 'C'),
    (2, 'What is zero waste?', 'No waste generation', 'Burning all waste', 'Burying waste', 'Exporting waste', 'A'),
    
    # Renewable Energy (module_id = 3)
    (3, 'Which is NOT a renewable energy source?', 'Solar', 'Wind', 'Coal', 'Hydroelectric', 'C'),
    (3, 'What percentage of global energy comes from renewables?', '10%', '30%', '50%', '70%', 'B'),
    (3, 'What is solar energy?', 'Energy from sun', 'Energy from soil', 'Energy from sound', 'Energy from salt', 'A'),
    (3, 'Which device converts sunlight to electricity?', 'Battery', 'Solar panel', 'Generator', 'Turbine', 'B'),
    (3, 'What is wind energy used for?', 'Cooling', 'Electricity generation', 'Heating only', 'Water purification', 'B'),
    (3, 'What is hydroelectric power?', 'Power from hydrogen', 'Power from water flow', 'Power from hydrants', 'Power from hydraulics', 'B'),
    (3, 'Which is a fossil fuel?', 'Solar', 'Wind', 'Petroleum', 'Geothermal', 'C'),
    (3, 'What is geothermal energy?', 'Energy from Earth heat', 'Energy from geometry', 'Energy from geography', 'Energy from geology', 'A'),
    (3, 'Which country leads in solar energy?', 'Russia', 'China', 'Brazil', 'Canada', 'B'),
    (3, 'What is biomass energy?', 'Energy from living organisms', 'Energy from minerals', 'Energy from metals', 'Energy from gases', 'A')
]

for q in questions:
    c.execute('INSERT INTO questions (module_id, question, option_a, option_b, option_c, option_d, correct_answer) VALUES (?, ?, ?, ?, ?, ?, ?)', q)

# Reset user progress
c.execute('DELETE FROM user_progress')

conn.commit()
conn.close()
print("Database fixed: 10 unique questions per module")
