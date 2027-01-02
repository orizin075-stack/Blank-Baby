#!/bin/bash
# look_run.sh <heap> <where the exit code goes>: the game once, under the recorder (oror_look.yml; twice in one job for a measure with something added, so that before and after come from the same machine)
G=$RUNNER_TEMP/game; export LIBGL_ALWAYS_SOFTWARE=1 ALSOFT_DRIVERS=null
# (059c) a flight recording of the game (the user: "very heavy"): where its threads spend their time
export JDK_JAVA_OPTIONS="-XX:+UnlockDiagnosticVMOptions -XX:+DebugNonSafepoints -XX:FlightRecorderOptions=stackdepth=128 -XX:StartFlightRecording=filename=$RUNNER_TEMP/look.jfr,settings=profile,dumponexit=true,maxsize=400m"
( while sleep 15; do
    if ls $G/crash-reports/*.txt > /dev/null 2>&1; then sleep 20; pkill -f forgeclient || pkill java; break; fi
  done ) & A=$!
# (r119) what lies in the memory, when a measure is nearly over
( while sleep 10; do
    if grep -q "heavy: done" $G/logs/latest.log 2>/dev/null; then J=$(pgrep -f forgeclient | head -1); J=${J:-$(pgrep java | head -1)}; "$JAVA_HOME/bin/jcmd" $J GC.heap_info > $RUNNER_TEMP/heap.txt 2>&1; "$JAVA_HOME/bin/jcmd" $J GC.class_histogram 2>&1 | head -n 400 > $RUNNER_TEMP/histogram.txt; [ "$MAT" = 1 ] && "$JAVA_HOME/bin/jcmd" $J GC.heap_dump $RUNNER_TEMP/heap.hprof; break; fi
  done ) & B=$!
# (r119, seen twice: all was done, or had crashed, and the game did not end) where its threads stand when it is over and does not go; then it is ended
( while sleep 10; do
    if grep -q "finished:" $G/look/result.txt 2>/dev/null || ls $G/crash-reports/*.txt > /dev/null 2>&1; then
      sleep 75; J=$(pgrep -f forgeclient | head -1); J=${J:-$(pgrep java | head -1)}; [ -n "$J" ] || break
      for i in 1 2 3; do echo "#### $(date -u +%T) still there"; "$JAVA_HOME/bin/jstack" -l $J || "$JAVA_HOME/bin/jstack" -F $J; sleep 5; done > $G/look/still_there.txt 2>&1; kill -9 $J; break
    fi
  done ) & D=$!
timeout 80m xvfb-run -a -s '-screen 0 1600x900x24' $RUNNER_TEMP/venv/bin/portablemc start neoforge::21.1.262 \
  --main-dir $RUNNER_TEMP/mc --mc-dir $G -u OrorTester --resolution 1600x900 --jvm "$JAVA_HOME/bin/java" \
  --jvm-arg=-Xmx$1,-Xms3G > $RUNNER_TEMP/client.out 2>&1 || echo "client exit code $?" | tee $2
kill $A $B $D 2>/dev/null; tail -n 40 $RUNNER_TEMP/client.out
