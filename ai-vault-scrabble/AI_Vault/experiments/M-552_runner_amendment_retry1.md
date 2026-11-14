# M552 runner amendment retry1

The first frozen runner expected a `play` field in M548 raw rows; the frozen M548 runner stores the move in captured stdout instead. It failed before the first baseline helper call and before oracle evaluation. Zero M552 controls/inference calls ran. Retry1 extracts the already frozen M548 treatment PLAY line from stdout; state selection and metric remain unchanged. Separate runner/freeze retained.
