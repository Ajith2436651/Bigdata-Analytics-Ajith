[
  {
    $match: {
      area_name: "Clackmannanshire"
    }
  },
  {
    $project: {
      _id: 0,
      area_name: 1,
      year: 1,
      gdhi_per_head: 1
    }
  },
  {
    $sort: {
      year: 1
    }
  }
]
