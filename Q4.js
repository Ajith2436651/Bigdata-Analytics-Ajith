[
  {
    $match: {
      income_band: "Low",
      age_group: "60 to 64"
    }
  },
  {
    $group: {
      _id: "$income_band",
      average_life_expectancy: {
        $avg: "$life_expectancy"
      },
      number_of_records: {
        $sum: 1
      }
    }
  }
]
