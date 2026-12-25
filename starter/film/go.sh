# bash film/go.sh small          one small picture of the middle of every shot, on a numbered sheet: film/small.jpg (about a minute). LOOK AT IT before anything bigger
# bash film/go.sh rough          small, every third picture: enough for a moving rough (the cut holds each picture for three)
# bash film/go.sh full           full size, every picture, picks up where it stopped. About 30 to 40 pictures a minute
# bash film/go.sh full p2,p3 frames/v2     only some shots, into another folder
# On a 6 GB graphics card: at most two Blenders at once, and no voice program at the same time
cd "$(dirname "$0")"; S=${SCENE:-scene.py}; W=$1; N=${2:+:$2}
case $W in
 small) D=frames/small_$(date +%H%M%S); mkdir -p $D; T=3 bash b.sh $S $D 40 8 mid3$N; python sheet.py $D small.jpg 9 200;;
 rough) D=${3:-frames/rough}; mkdir -p $D; T=3 bash b.sh $S $D 40 6 all3$N;;
 full) D=${3:-frames/full}; mkdir -p $D; T=3 bash b.sh $S $D 100 24 all$N keep; ls $D | wc -l;;
 check) T=60 bash b.sh check_scene.py $S;;
esac
