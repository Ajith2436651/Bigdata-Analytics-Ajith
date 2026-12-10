[
  { $match: { age_group: "<1" } },
  { $group: {
      _id: "$income_band",
      average_life_expectancy: { $avg: "$life_expectancy" },
      number_of_records: { $sum: 1 }
  } }
]