//
// Created by Saeed Rashidi on 7/7/22.
//

#ifndef __COLLECTIVE_PLAN_H__
#define __COLLECTIVE_PLAN_H__

#include <vector>

#include "astra-sim/system/Common.hh"
#include "astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh"

namespace AstraSim {

class CollectivePlan {
  public:
    LogicalTopology* topology;
    std::vector<CollectiveImpl*> implementation_per_dimension;
    std::vector<bool> dimensions_involved;
    // If true, the plan owns `topology` and deletes it.
    bool should_be_removed;
    // If true, the plan owns the objects in `implementation_per_dimension` and
    // deletes them. Implementations that come from the rank's
    // CollectiveImplLookup are shared by all plans of the rank, so a plan must
    // not delete them.
    bool impls_should_be_removed;
    CollectivePlan(LogicalTopology* topology,
                   std::vector<CollectiveImpl*> implementation_per_dimension,
                   std::vector<bool> dimensions_involved,
                   bool should_be_removed,
                   bool impls_should_be_removed = false);
    ~CollectivePlan();
};

}  // namespace AstraSim
#endif /* __COLLECTIVE_PLAN_H__ */
