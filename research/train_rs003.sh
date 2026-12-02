#!/bin/sh
set -eu
root=data/private/rs003
export OMP_THREAD_LIMIT=2
combine_tessdata -e "$root/fra.traineddata" "$root/fra.lstm"
for arm in clean augmented; do
    lstmtraining --continue_from "$root/fra.lstm" --traineddata "$root/fra.traineddata" \
        --train_listfile "$root/$arm.list" --model_output "$root/$arm-adapt" \
        --learning_rate 0.0001 --max_iterations 1500 --target_error_rate 0 \
        > "$root/$arm-training.log" 2>&1
    lstmtraining --stop_training --continue_from "$root/$arm-adapt_checkpoint" \
        --traineddata "$root/fra.traineddata" --model_output "$root/$arm-adapt.traineddata"
done
