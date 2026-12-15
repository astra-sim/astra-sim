Communicator Group Teardown Regression Test

BINARY:
    Analytical backend with congestion awareness.

INPUTS:
    WORKLOAD:
        Eight generated Chakra traces. Every rank runs one 1 MiB All-Reduce in
        its group of four ranks (group 1: ranks 0-3, group 2: ranks 4-7), then
        one 1 MiB All-Reduce in its group of two ranks (groups 3-6: {0, 4},
        {1, 5}, {2, 6} and {3, 7}). Each rank therefore builds two collective
        plans for All-Reduce, one in each communicator group it belongs to.
    SYSTEM:
        Native ring collectives, one implementation per collective.
    NETWORK:
        Single dimensional ring of 8 NPUs.
    MEMORY:
        No remote memory expansion.

VALIDATION:
    The simulator must exit with status 0, and all eight ranks must report
    completion. Both plans of a rank use the All-Reduce implementation that
    the rank's CollectiveImplLookup owns. Before the fix, each plan deleted
    it when the communicator groups were destroyed at the end of the
    simulation. The test runs the simulator with the per-thread cache and
    the fast bins of glibc's malloc disabled, so that this double free
    aborts the run. With glibc's default settings, it can go unnoticed.
