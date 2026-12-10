[
  {
    $match: {
      area_name: "Clackmannanshire",
      age_group: "60 to 64"
    }
  },
  {
    $project: {
      _id: 0,
      area_name: 1,
      period: 1,
      year: 1,
      sex: 1,
      life_expectancy: 1
    }
  },
  {
    $sort: {
      year: 1,
      sex: 1
    }
  }
]
