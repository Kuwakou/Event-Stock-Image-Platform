from flask_wtf import FlaskForm
from wtforms.fields import SubmitField, StringField, PasswordField, SelectField
from wtforms.fields import TextAreaField, RadioField, DecimalField, IntegerField, FloatField
from wtforms.fields import DateTimeLocalField
from flask_wtf.file import FileField, FileAllowed
from wtforms.validators import InputRequired, email


class LoginForm(FlaskForm):
    """Form for user login."""
    username = StringField("Username", validators=[InputRequired()])
    password = PasswordField("Password", validators=[InputRequired()])
    submit = SubmitField("Login")


class RegisterForm(FlaskForm):
    """Form for user registry."""
    username = StringField("Username", validators=[InputRequired()])
    password = PasswordField("Password", validators=[InputRequired()])
    email = StringField("Email", validators=[InputRequired(), email()])
    firstname = StringField("Your first name", validators=[InputRequired()])
    surname = StringField("Your surname", validators=[InputRequired()])
    role = SelectField("Role", choices=[
                       ('customer', 'Customer'), ('vendor', 'Vendor')], validators=[InputRequired()])
    submit = SubmitField("Make Account")


class AddItemForm(FlaskForm):
    """Form for adding an item."""
    item_title = StringField("Photo Name", validators=[InputRequired()])
    item_description = TextAreaField(
        "Description", validators=[InputRequired()])
    item_stock = IntegerField("Stock", validators=[InputRequired()])
    item_price = DecimalField("Price", validators=[InputRequired()])
    item_image = FileField('Product Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Only image files are allowed!')
    ])
    item_tags = StringField('Tags (comma separated)',
                            validators=[InputRequired()])
    item_location = StringField('Location', validators=[InputRequired()])
    item_camera = StringField('Camera Model', validators=[InputRequired()])
    item_license = StringField('License', validators=[InputRequired()])
    tour_submit = SubmitField("Add Item")
from wtforms import StringField, TextAreaField, SelectField, DecimalField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from flask_wtf.file import FileField, FileRequired, FileAllowed

_stripper = lambda v: v.strip() if isinstance(v, str) else v

ALLOWED = ['jpg','jpeg','png','webp','gif']
resolutions = [
        ('6000x4000','6000x4000'),
        ('4096x2731','4096x2731'),
        ('4000x2667','4000x2667'),
        ('3840x2160','3840x2160'),
        ('2048x2048','2048x2048'),
    ]

class VendorUploadFormDB(FlaskForm):
    title = StringField(
        'Title',
        filters=[_stripper],
        validators=[DataRequired(message="Title is required."), Length(max=200)]
    )
    description = TextAreaField('Description', filters=[_stripper], validators=[Optional()])
    event_id = SelectField('Event', coerce=int, validators=[DataRequired()])
    resolution = SelectField('Resolution', choices=[...], validators=[DataRequired()])
    fmt = SelectField('Format', choices=[('jpg','JPG'),('png','PNG'),('webp','WEBP')], validators=[DataRequired()])
    price = DecimalField('Price', places=2, validators=[Optional(), NumberRange(min=0)])
    image = FileField(
        'Image',
        validators=[
            FileRequired(message="Image file is required."),
            FileAllowed(ALLOWED, "Only images are allowed (jpg, jpeg, png, webp, gif).")
        ]
    )
    submit = SubmitField('Upload Image')

class VendorEditFormDB(FlaskForm):
    title = StringField('Title', filters=[_stripper], validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[Optional()])
    event_id = SelectField('Event', coerce=int, validators=[DataRequired()])
    resolution = SelectField('Resolution', choices=resolutions, validators=[DataRequired()])
    fmt = SelectField('Format', choices=[('jpg','JPG'),('png','PNG'),('webp','WEBP')], validators=[DataRequired()])
    price = DecimalField('Price', places=2, validators=[Optional(), NumberRange(min=0)])
    image = FileField('Image', validators=[Optional(), FileAllowed(ALLOWED, 'Images only!')])
    submit = SubmitField('Save changes')
