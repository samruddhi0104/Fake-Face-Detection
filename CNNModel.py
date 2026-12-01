def main():

        import os
        import numpy as np
        import matplotlib.pyplot as plt
        from keras import optimizers
        from keras.models import Sequential
        from keras.layers import Conv2D, MaxPooling2D, Flatten, Input
        from keras.layers import Dense, Dropout
        from tensorflow.keras.preprocessing.image import ImageDataGenerator

        basepath = os.path.dirname(os.path.abspath(__file__))

        classifier = Sequential()
        classifier.add(Input(shape=(64, 64, 3)))
        classifier.add(Conv2D(32, (1, 1), activation='relu'))
        classifier.add(MaxPooling2D(pool_size=(2, 2)))
        classifier.add(Conv2D(32, (1, 1), activation='relu'))
        classifier.add(MaxPooling2D(pool_size=(2, 2)))
        classifier.add(Conv2D(64, (1, 1), activation='relu'))
        classifier.add(MaxPooling2D(pool_size=(2, 2)))
        classifier.add(Flatten())
        classifier.add(Dense(256, activation='relu'))
        classifier.add(Dropout(0.5))
        classifier.add(Dense(2, activation='softmax'))

        classifier.compile(
                optimizer=optimizers.SGD(learning_rate=0.01),
                loss='categorical_crossentropy',
                metrics=['accuracy'],
        )

        train_datagen = ImageDataGenerator(
                rescale=1.0 / 255,
                shear_range=0.2,
                zoom_range=0.2,
                horizontal_flip=True,
        )
        test_datagen = ImageDataGenerator(rescale=1.0 / 255)

        training_set = train_datagen.flow_from_directory(
                os.path.join(basepath, 'training_set'),
                target_size=(64, 64),
                batch_size=32,
                class_mode='categorical',
        )

        test_set = test_datagen.flow_from_directory(
                os.path.join(basepath, 'test_set'),
                target_size=(64, 64),
                batch_size=32,
                class_mode='categorical',
        )

        steps_per_epoch = int(np.ceil(training_set.samples / 32))
        val_steps = int(np.ceil(test_set.samples / 32))

        model = classifier.fit(
                training_set,
                steps_per_epoch=steps_per_epoch,
                epochs=1000,
                validation_data=test_set,
                validation_steps=val_steps,
        )

        classifier.save(os.path.join(basepath, 'face_model.h5'))

        scores = classifier.evaluate(test_set, verbose=1)
        test_msg = "Testing Accuracy: %.2f%%" % (scores[1] * 100)
        print(test_msg)

        scores = classifier.evaluate(training_set, verbose=1)
        train_msg = "Training Accuracy: %.2f%%" % (scores[1] * 100)
        print(train_msg)

        plt.plot(model.history['accuracy'])
        plt.plot(model.history['val_accuracy'])
        plt.title('model accuracy')
        plt.ylabel('accuracy')
        plt.xlabel('epoch')
        plt.legend(['train', 'test'], loc='upper left')
        plt.savefig(os.path.join(basepath, 'accuracy.png'), bbox_inches='tight')
        plt.show()

        plt.plot(model.history['loss'])
        plt.plot(model.history['val_loss'])
        plt.title('model loss')
        plt.ylabel('loss')
        plt.xlabel('epoch')
        plt.legend(['train', 'test'], loc='upper left')
        plt.savefig(os.path.join(basepath, 'loss.png'), bbox_inches='tight')
        plt.show()

        return test_msg + '\n' + train_msg
